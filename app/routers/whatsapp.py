"""
WhatsApp webhook router for PaceCoach.

Handles:
- Webhook verification (GET)
- Incoming messages (POST)
"""

import logging
from datetime import datetime

from fastapi import APIRouter, Query, Request, Response, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.models.conversation import Conversation
from app.models.workout import Workout
from app.models.weekly_plan import WeeklyPlan
from app.services.whatsapp import parse_incoming_message, send_message
from app.services.coach_ai import process_message
from app.services.training_plan import format_plan_message

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhook", tags=["whatsapp"])


@router.get("")
async def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
):
    """WhatsApp webhook verification endpoint."""
    if hub_mode == "subscribe" and hub_verify_token == settings.WHATSAPP_VERIFY_TOKEN:
        logger.info("WhatsApp webhook verified successfully")
        return Response(content=hub_challenge, media_type="text/plain")
    logger.warning(f"Webhook verification failed. Mode: {hub_mode}, Token: {hub_verify_token}")
    return Response(content="Verification failed", status_code=403)


@router.post("")
async def receive_message(request: Request, db: AsyncSession = Depends(get_db)):
    """Handle incoming WhatsApp messages."""
    body = await request.json()
    logger.info(f"Webhook payload: {body}")

    # Parse the incoming message
    parsed = parse_incoming_message(body)
    if not parsed:
        return {"status": "ok"}  # Acknowledge but ignore (status updates, etc.)

    phone = parsed["phone"]
    user_message = parsed["message"]

    logger.info(f"Message from {phone}: {user_message[:100]}")

    # Get or create user
    user = await _get_or_create_user(db, phone)

    # Save user message to conversation history
    conv_msg = Conversation(user_id=user.id, role="user", content=user_message)
    db.add(conv_msg)
    await db.flush()

    # Get conversation history
    history = await _get_conversation_history(db, user.id)

    # Build user data dict for the AI
    user_data = _user_to_dict(user)

    # Process through AI
    result = await process_message(user_message, user_data, history)

    # Apply profile updates
    if result.get("profile_updates"):
        await _apply_profile_updates(db, user, result["profile_updates"])

    # Save plan if generated
    if result.get("plan_generated"):
        plan = result["plan_generated"]
        weekly_plan = WeeklyPlan(
            user_id=user.id,
            week_number=plan["week_number"],
            phase=plan["phase"],
            total_volume_km=plan["total_volume_km"],
            plan_data=plan,
            plan_message=result["response_text"],
            sent=1,
            sent_at=datetime.utcnow(),
        )
        db.add(weekly_plan)

        # Create workout entries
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
    if result["response_text"]:
        conv_resp = Conversation(user_id=user.id, role="assistant", content=result["response_text"])
        db.add(conv_resp)

    # Update last message timestamp
    user.last_message_at = datetime.utcnow()
    await db.commit()

    # Send response via WhatsApp
    if result["response_text"]:
        await send_message(phone, result["response_text"])

    return {"status": "ok"}


async def _get_or_create_user(db: AsyncSession, phone: str) -> User:
    """Get existing user or create new one."""
    result = await db.execute(select(User).where(User.whatsapp_number == phone))
    user = result.scalar_one_or_none()

    if not user:
        user = User(whatsapp_number=phone, onboarding_step=0, onboarding_complete=False)
        db.add(user)
        await db.flush()
        logger.info(f"New user created: {phone}")

    return user


async def _get_conversation_history(db: AsyncSession, user_id: int, limit: int = 20) -> list:
    """Get recent conversation history for a user."""
    result = await db.execute(
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.created_at.desc())
        .limit(limit)
    )
    messages = result.scalars().all()
    messages.reverse()  # Chronological order
    return [{"role": m.role, "content": m.content} for m in messages]


def _user_to_dict(user: User) -> dict:
    """Convert User model to dict for AI context."""
    return {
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


async def _apply_profile_updates(db: AsyncSession, user: User, updates: dict):
    """Apply profile updates from the AI response to the user model."""
    field_mapping = {
        "name": "name",
        "experience_level": "experience_level",
        "weekly_km": "weekly_km",
        "running_days_per_week": "running_days_per_week",
        "goal_type": "goal_type",
        "goal_distance": "goal_distance",
        "goal_race_name": "goal_race_name",
        "health_notes": "health_notes",
        "preferred_days": "preferred_days",
        "blocked_days": "blocked_days",
    }

    for key, attr in field_mapping.items():
        if key in updates and updates[key] is not None:
            setattr(user, attr, updates[key])

    if "goal_race_date" in updates and updates["goal_race_date"]:
        try:
            user.goal_race_date = datetime.strptime(updates["goal_race_date"], "%Y-%m-%d")
        except (ValueError, TypeError):
            pass

    # Handle VDOT update if included
    if "vdot" in updates:
        user.vdot = updates["vdot"]

    # Advance onboarding
    if updates.get("advance_onboarding"):
        user.onboarding_step = (user.onboarding_step or 0) + 1
        if user.onboarding_step >= 9:
            user.onboarding_complete = True

    await db.flush()
