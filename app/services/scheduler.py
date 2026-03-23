"""
Scheduler for PaceCoach.

Handles periodic tasks:
- Weekly plan generation and delivery (every Monday)
- Weekly report generation (every Sunday evening)
"""

import logging
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session
from app.models.user import User
from app.models.weekly_plan import WeeklyPlan
from app.models.workout import Workout
from app.models.nutrition_plan import NutritionPlan
from app.services.training_plan import (
    generate_weekly_plan,
    format_plan_message,
    get_current_phase,
    get_base_weekly_volume,
    calculate_total_weeks,
)
from app.services.nutrition import format_meal_reminder
from app.services.whatsapp import send_message

logger = logging.getLogger(__name__)


async def send_weekly_plans():
    """
    Generate and send weekly plans to all active users.
    Called every Monday morning.
    """
    logger.info("Starting weekly plan generation...")

    async with async_session() as db:
        result = await db.execute(
            select(User).where(
                User.onboarding_complete == True,
                User.vdot.isnot(None),
            )
        )
        users = result.scalars().all()

        sent_count = 0
        for user in users:
            try:
                await _generate_and_send_plan(db, user)
                sent_count += 1
            except Exception as e:
                logger.error(f"Error generating plan for user {user.id}: {e}")

        await db.commit()
        logger.info(f"Weekly plans sent to {sent_count}/{len(users)} users")


async def _generate_and_send_plan(db: AsyncSession, user: User):
    """Generate and send a weekly plan for a single user."""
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

    # Update user state
    user.current_week = week
    user.current_phase = phase
    user.total_weeks = total_weeks

    # Save plan
    weekly_plan = WeeklyPlan(
        user_id=user.id,
        week_number=week,
        phase=phase,
        total_volume_km=plan["total_volume_km"],
        plan_data=plan,
        plan_message=formatted,
        sent=1,
        sent_at=datetime.utcnow(),
    )
    db.add(weekly_plan)

    # Create workout entries
    for workout in plan.get("workouts", []):
        w = Workout(
            user_id=user.id,
            week_number=week,
            day_of_week=workout["day"],
            phase=phase,
            workout_type=workout["type"],
            description=workout["description"],
            planned_distance_km=workout.get("distance_km"),
            planned_duration_min=workout.get("duration_min"),
            planned_pace=workout.get("pace"),
            planned_zone=workout.get("zone"),
            workout_details=workout.get("details"),
        )
        db.add(w)

    # Send via WhatsApp
    await send_message(user.whatsapp_number, formatted)
    logger.info(f"Weekly plan sent to user {user.id} (week {week})")


async def send_weekly_reports():
    """
    Generate and send weekly reports to Pro users.
    Called every Sunday evening.
    """
    logger.info("Starting weekly report generation...")

    async with async_session() as db:
        result = await db.execute(
            select(User).where(
                User.onboarding_complete == True,
                User.vdot.isnot(None),
            )
        )
        users = result.scalars().all()

        for user in users:
            try:
                report = await _generate_weekly_report(db, user)
                if report:
                    await send_message(user.whatsapp_number, report)
            except Exception as e:
                logger.error(f"Error generating report for user {user.id}: {e}")

    logger.info("Weekly reports completed")


async def send_nutrition_reminders(meal_key: str):
    """
    Send nutrition reminders for a specific meal to all users with active plans.

    Args:
        meal_key: Key identifying the meal (e.g., 'shot_matinal', 'almoco')
    """
    meal_display_names = {
        "shot_matinal": "Shot Matinal",
        "pre_treino": "Pre-treino",
        "cafe_da_manha": "Cafe da Manha",
        "lanche_da_manha": "Lanche da Manha",
        "almoco": "Almoco",
        "lanche_da_tarde_1": "Lanche da Tarde 1",
        "lanche_da_tarde_2": "Lanche da Tarde 2",
        "jantar": "Jantar",
        "shot_noturno": "Shot Noturno",
        "hidratacao": "Hidratacao",
    }

    logger.info(f"Sending nutrition reminders for: {meal_key}")

    async with async_session() as db:
        # Get all active nutrition plans with reminders enabled
        result = await db.execute(
            select(NutritionPlan).where(
                NutritionPlan.active == True,
                NutritionPlan.reminders_enabled == True,
            )
        )
        plans = result.scalars().all()

        sent_count = 0
        for plan in plans:
            try:
                # Get the user
                user_result = await db.execute(
                    select(User).where(User.id == plan.user_id)
                )
                user = user_result.scalar_one_or_none()
                if not user:
                    continue

                # Find the matching meal in the plan
                meals = plan.meals or []
                display_name = meal_display_names.get(meal_key, meal_key)

                matching_meal = None
                for meal in meals:
                    if meal.get("name", "").lower().replace(" ", "_") == meal_key.lower():
                        matching_meal = meal
                        break
                    if meal.get("name", "") == display_name:
                        matching_meal = meal
                        break

                if not matching_meal:
                    # Special case: hydration reminder
                    if meal_key == "hidratacao":
                        await send_message(
                            user.whatsapp_number,
                            f"💧 *Lembrete de Hidratacao*\n\n"
                            f"{user.name or 'Oi'}, lembre de beber agua! "
                            f"Meta: 2.5L por dia."
                        )
                        sent_count += 1
                    continue

                # Format and send the reminder
                reminder_msg = format_meal_reminder(matching_meal, user.name or "")
                await send_message(user.whatsapp_number, reminder_msg)
                sent_count += 1

            except Exception as e:
                logger.error(f"Error sending nutrition reminder to user {plan.user_id}: {e}")

        logger.info(f"Nutrition reminders ({meal_key}) sent to {sent_count} users")


async def _generate_weekly_report(db: AsyncSession, user: User) -> str:
    """Generate a weekly summary report for a user."""
    week = user.current_week or 1

    # Get workouts for this week
    result = await db.execute(
        select(Workout).where(
            Workout.user_id == user.id,
            Workout.week_number == week,
        )
    )
    workouts = result.scalars().all()

    if not workouts:
        return ""

    total_planned = len(workouts)
    completed = sum(1 for w in workouts if w.completed)
    total_distance = sum(w.actual_distance_km or 0 for w in workouts if w.completed)
    planned_distance = sum(w.planned_distance_km or 0 for w in workouts)
    avg_pse = 0
    pse_count = 0
    for w in workouts:
        if w.pse:
            avg_pse += w.pse
            pse_count += 1
    if pse_count > 0:
        avg_pse = round(avg_pse / pse_count, 1)

    completion_pct = round(completed / total_planned * 100) if total_planned > 0 else 0

    phase_name = user.current_phase or "base"
    total_weeks = user.total_weeks or 12

    report = (
        f"📊 *Resumo da semana {week}/{total_weeks}*\n\n"
        f"✅ Treinos completados: {completed}/{total_planned}\n"
        f"📏 Volume: {total_distance:.1f} km (alvo: {planned_distance:.1f} km) — {completion_pct}%\n"
    )

    if avg_pse > 0:
        report += f"😊 PSE média: {avg_pse}/10\n"

    report += f"\n🎯 Próxima semana: Semana {week + 1} — continuando fase de {phase_name}\n"
    report += "\nBom descanso! 😴"

    return report
