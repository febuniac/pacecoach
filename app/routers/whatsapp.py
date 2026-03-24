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
from app.models.nutrition_plan import NutritionPlan
from app.services.whatsapp import parse_incoming_message, send_message
from app.services.coach_ai import process_message
from app.services.training_plan import format_plan_message
from app.services.nutrition import (
    download_whatsapp_media,
    extract_text_from_pdf,
    parse_meals_from_text,
    get_default_reminder_times,
)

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
    msg_type = parsed["type"]
    media_id = parsed.get("media_id")
    file_name = parsed.get("file_name")
    mime_type = parsed.get("mime_type", "")

    logger.info(f"Message from {phone} (type={msg_type}): {user_message[:100]}")

    # Get or create user
    user = await _get_or_create_user(db, phone)

    # Handle document uploads (PDF nutrition plans)
    if msg_type == "document" and media_id and mime_type == "application/pdf":
        await _handle_nutrition_pdf(db, user, phone, media_id, file_name)
        return {"status": "ok"}

    # Save user message to conversation history
    conv_msg = Conversation(user_id=user.id, role="user", content=user_message)
    db.add(conv_msg)
    await db.flush()

    # Get conversation history
    history = await _get_conversation_history(db, user.id)

    # Build user data dict for the AI
    user_data = _user_to_dict(user)

    # Get active nutrition plan if exists
    nutrition_context = await _get_nutrition_context(db, user.id)

    # Process through AI
    result = await process_message(user_message, user_data, history, nutrition_context=nutrition_context)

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


async def _handle_nutrition_pdf(db: AsyncSession, user: User, phone: str, media_id: str, file_name: str):
    """Handle an uploaded PDF nutrition plan."""
    logger.info(f"Processing nutrition PDF from user {user.id}: {file_name}")

    # Send acknowledgment
    await send_message(phone, "Recebi seu plano alimentar! Estou analisando o PDF... ")

    # Download the PDF
    pdf_bytes = await download_whatsapp_media(media_id)
    if not pdf_bytes:
        await send_message(phone, "Nao consegui baixar o arquivo. Pode enviar novamente?")
        return

    # Extract text from PDF
    plan_text = extract_text_from_pdf(pdf_bytes)
    if not plan_text.strip():
        await send_message(phone, "Nao consegui ler o conteudo do PDF. O arquivo pode estar escaneado como imagem. Pode me enviar o plano como texto?")
        return

    # Parse meals structure
    meals = parse_meals_from_text(plan_text)

    # Deactivate any existing plans
    existing_plans = await db.execute(
        select(NutritionPlan).where(
            NutritionPlan.user_id == user.id,
            NutritionPlan.active == True,
        )
    )
    for old_plan in existing_plans.scalars().all():
        old_plan.active = False

    # Save new plan
    nutrition_plan = NutritionPlan(
        user_id=user.id,
        plan_text=plan_text,
        meals=meals,
        file_name=file_name,
        active=True,
        reminders_enabled=True,
        reminder_times=get_default_reminder_times(),
    )
    db.add(nutrition_plan)

    # Save to conversation history
    conv_msg = Conversation(
        user_id=user.id,
        role="user",
        content=f"[Enviou plano alimentar: {file_name}]",
    )
    db.add(conv_msg)

    # Generate confirmation message
    meal_names = [m["name"] for m in meals] if meals else []
    meal_list = "\n".join(f"  - {name}" for name in meal_names)

    response = (
        f"Pronto! Analisei seu plano alimentar.\n\n"
        f"Encontrei {len(meals)} refeicoes/momentos:\n{meal_list}\n\n"
        f"Agora posso:\n"
        f"1. Responder perguntas sobre seu plano\n"
        f"2. Te lembrar nos horarios das refeicoes\n"
        f"3. Sugerir o que comer antes/depois dos treinos\n\n"
        f"Os lembretes estao ativados! Para desativar, diga \"desativar lembretes\".\n"
        f"Pode me perguntar qualquer coisa sobre sua alimentacao!"
    )

    conv_resp = Conversation(user_id=user.id, role="assistant", content=response)
    db.add(conv_resp)

    user.last_message_at = datetime.utcnow()
    await db.commit()

    await send_message(phone, response)
    logger.info(f"Nutrition plan saved for user {user.id}: {len(meals)} meals parsed")


async def _get_nutrition_context(db: AsyncSession, user_id: int) -> str:
    """Get the active nutrition plan context for a user."""
    result = await db.execute(
        select(NutritionPlan).where(
            NutritionPlan.user_id == user_id,
            NutritionPlan.active == True,
        ).order_by(NutritionPlan.created_at.desc()).limit(1)
    )
    plan = result.scalar_one_or_none()
    if not plan:
        return ""

    from app.services.nutrition import build_nutrition_context
    return build_nutrition_context(plan.plan_text, plan.meals or [])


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
