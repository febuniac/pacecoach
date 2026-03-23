"""
Test chat router for PaceCoach.

Provides HTTP endpoints to simulate WhatsApp conversations
for testing purposes when WhatsApp Business is not yet configured.
"""

import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User
from app.models.conversation import Conversation
from app.models.workout import Workout
from app.models.weekly_plan import WeeklyPlan
from app.services.coach_ai import process_message
from app.services.vdot import calculate_vdot, get_training_paces, time_to_seconds
from app.services.training_plan import (
    generate_weekly_plan,
    format_plan_message,
    get_current_phase,
    get_base_weekly_volume,
    calculate_total_weeks,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["test"])


class ChatRequest(BaseModel):
    phone: str  # Simulated phone number (use any string as ID)
    message: str


class ChatResponse(BaseModel):
    response: str
    user_id: int
    onboarding_step: int
    onboarding_complete: bool
    profile_updates: dict
    plan_generated: bool


class VDOTRequest(BaseModel):
    distance: str  # "5k", "10k", "21k", "42k"
    time: str  # "25:30", "55:00", "1:45:00"


class PlanRequest(BaseModel):
    phone: str


@router.post("/chat", response_model=ChatResponse)
async def test_chat(req: ChatRequest, db: AsyncSession = Depends(get_db)):
    """
    Simulate a WhatsApp conversation for testing.
    
    Use any phone number string as a user identifier.
    The AI will process the message and return a response,
    just like it would via WhatsApp.
    """
    phone = req.phone
    user_message = req.message

    # Get or create user
    result = await db.execute(select(User).where(User.whatsapp_number == phone))
    user = result.scalar_one_or_none()

    if not user:
        user = User(whatsapp_number=phone, onboarding_step=0, onboarding_complete=False)
        db.add(user)
        await db.flush()

    # Save user message
    conv_msg = Conversation(user_id=user.id, role="user", content=user_message)
    db.add(conv_msg)
    await db.flush()

    # Get conversation history
    hist_result = await db.execute(
        select(Conversation)
        .where(Conversation.user_id == user.id)
        .order_by(Conversation.created_at.desc())
        .limit(20)
    )
    messages = hist_result.scalars().all()
    messages.reverse()
    history = [{"role": m.role, "content": m.content} for m in messages]

    # Build user data
    user_data = {
        "id": user.id,
        "name": user.name,
        "experience_level": user.experience_level,
        "weekly_km": user.weekly_km,
        "running_days_per_week": user.running_days_per_week,
        "preferred_days": user.preferred_days,
        "blocked_days": user.blocked_days,
        "vdot": user.vdot,
        "goal_type": user.goal_type,
        "goal_distance": user.goal_distance,
        "goal_race_name": user.goal_race_name,
        "goal_race_date": str(user.goal_race_date) if user.goal_race_date else None,
        "health_notes": user.health_notes,
        "subscription_plan": user.subscription_plan,
        "garmin_connected": user.garmin_connected,
        "onboarding_step": user.onboarding_step,
        "onboarding_complete": user.onboarding_complete,
        "current_phase": user.current_phase,
        "current_week": user.current_week,
        "total_weeks": user.total_weeks,
    }

    # Process through AI
    ai_result = await process_message(user_message, user_data, history)

    # Apply profile updates
    profile_updates = ai_result.get("profile_updates", {})
    if profile_updates:
        for key, value in profile_updates.items():
            if key == "advance_onboarding" and value:
                user.onboarding_step = (user.onboarding_step or 0) + 1
                if user.onboarding_step >= 9:
                    user.onboarding_complete = True
            elif key == "goal_race_date" and value:
                try:
                    user.goal_race_date = datetime.strptime(value, "%Y-%m-%d")
                except (ValueError, TypeError):
                    pass
            elif hasattr(user, key) and value is not None:
                setattr(user, key, value)

    # Save plan if generated
    plan_generated = ai_result.get("plan_generated") is not None
    if ai_result.get("plan_generated"):
        plan = ai_result["plan_generated"]
        weekly_plan = WeeklyPlan(
            user_id=user.id,
            week_number=plan["week_number"],
            phase=plan["phase"],
            total_volume_km=plan["total_volume_km"],
            plan_data=plan,
            plan_message=ai_result["response_text"],
            sent=1,
            sent_at=datetime.utcnow(),
        )
        db.add(weekly_plan)

        for workout in plan.get("workouts", []):
            w = Workout(
                user_id=user.id,
                week_number=plan["week_number"],
                day_of_week=workout["day"],
                phase=plan["phase"],
                workout_type=workout["type"],
                description=workout["description"],
                planned_distance_km=workout.get("distance_km"),
                planned_duration_min=workout.get("duration_min"),
                planned_pace=workout.get("pace"),
                planned_zone=workout.get("zone"),
                workout_details=workout.get("details"),
            )
            db.add(w)

    # Save assistant response
    if ai_result["response_text"]:
        conv_resp = Conversation(user_id=user.id, role="assistant", content=ai_result["response_text"])
        db.add(conv_resp)

    user.last_message_at = datetime.utcnow()
    await db.commit()
    await db.refresh(user)

    return ChatResponse(
        response=ai_result["response_text"],
        user_id=user.id,
        onboarding_step=user.onboarding_step or 0,
        onboarding_complete=user.onboarding_complete or False,
        profile_updates=profile_updates,
        plan_generated=plan_generated,
    )


@router.post("/vdot")
async def calculate_vdot_endpoint(req: VDOTRequest):
    """Calculate VDOT and training paces from a race result."""
    time_seconds = time_to_seconds(req.time)
    vdot_value = calculate_vdot(req.distance, time_seconds)
    paces = get_training_paces(vdot_value)
    return {
        "vdot": vdot_value,
        "paces": paces["paces"],
        "race_predictions": paces["race_predictions"],
    }


@router.post("/generate-plan")
async def generate_plan_endpoint(req: PlanRequest, db: AsyncSession = Depends(get_db)):
    """Generate a weekly training plan for a user."""
    result = await db.execute(select(User).where(User.whatsapp_number == req.phone))
    user = result.scalar_one_or_none()

    if not user:
        return {"error": "User not found. Send a chat message first to create a user."}

    if not user.vdot:
        return {"error": "User has no VDOT set. Complete onboarding first."}

    total_weeks = calculate_total_weeks(user.goal_race_date, user.goal_type or "consistency")
    week = (user.current_week or 0) + 1
    phase = get_current_phase(week, total_weeks)
    base_volume = get_base_weekly_volume(
        user.experience_level or "intermediate",
        user.running_days_per_week or 4,
        user.weekly_km,
    )

    plan = generate_weekly_plan(
        vdot=user.vdot,
        experience_level=user.experience_level or "intermediate",
        running_days=user.running_days_per_week or 4,
        phase=phase,
        week_number=week,
        total_weeks=total_weeks,
        base_volume_km=base_volume,
        preferred_days=user.preferred_days,
        blocked_days=user.blocked_days,
        goal_distance=user.goal_distance,
    )

    formatted = format_plan_message(plan)

    # Save
    user.current_week = week
    user.current_phase = phase
    user.total_weeks = total_weeks

    weekly_plan = WeeklyPlan(
        user_id=user.id,
        week_number=week,
        phase=phase,
        total_volume_km=plan["total_volume_km"],
        plan_data=plan,
        plan_message=formatted,
    )
    db.add(weekly_plan)
    await db.commit()

    return {"plan": plan, "formatted": formatted}


@router.get("/user/{phone}")
async def get_user_profile(phone: str, db: AsyncSession = Depends(get_db)):
    """Get a user's profile and training data."""
    result = await db.execute(select(User).where(User.whatsapp_number == phone))
    user = result.scalar_one_or_none()

    if not user:
        return {"error": "User not found"}

    # Get conversation history
    hist_result = await db.execute(
        select(Conversation)
        .where(Conversation.user_id == user.id)
        .order_by(Conversation.created_at.desc())
        .limit(50)
    )
    conversations = hist_result.scalars().all()
    conversations.reverse()

    # Get workouts
    workout_result = await db.execute(
        select(Workout)
        .where(Workout.user_id == user.id)
        .order_by(Workout.created_at.desc())
        .limit(20)
    )
    workouts = workout_result.scalars().all()

    paces = None
    if user.vdot:
        paces = get_training_paces(user.vdot)

    return {
        "user": {
            "id": user.id,
            "name": user.name,
            "phone": user.whatsapp_number,
            "experience_level": user.experience_level,
            "weekly_km": user.weekly_km,
            "vdot": user.vdot,
            "paces": paces,
            "goal_type": user.goal_type,
            "goal_distance": user.goal_distance,
            "goal_race_name": user.goal_race_name,
            "goal_race_date": str(user.goal_race_date) if user.goal_race_date else None,
            "running_days_per_week": user.running_days_per_week,
            "onboarding_step": user.onboarding_step,
            "onboarding_complete": user.onboarding_complete,
            "current_phase": user.current_phase,
            "current_week": user.current_week,
            "total_weeks": user.total_weeks,
            "subscription_plan": user.subscription_plan,
        },
        "conversations": [
            {"role": c.role, "content": c.content, "created_at": str(c.created_at)}
            for c in conversations
        ],
        "workouts": [
            {
                "type": w.workout_type,
                "day": w.day_of_week,
                "distance_km": w.planned_distance_km,
                "completed": w.completed,
                "pse": w.pse,
            }
            for w in workouts
        ],
    }


@router.get("/users")
async def list_users(db: AsyncSession = Depends(get_db)):
    """List all users (for testing/admin)."""
    result = await db.execute(select(User).order_by(User.created_at.desc()))
    users = result.scalars().all()
    return {
        "users": [
            {
                "id": u.id,
                "name": u.name,
                "phone": u.whatsapp_number,
                "onboarding_complete": u.onboarding_complete,
                "vdot": u.vdot,
                "current_phase": u.current_phase,
                "subscription_plan": u.subscription_plan,
            }
            for u in users
        ]
    }
