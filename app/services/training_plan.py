"""
Training Plan Generator for PaceCoach.

Generates periodized training plans based on:
- Jack Daniels' Running Formula (VDOT, phases)
- Stephen Seiler's 80/20 polarized model
- Mujika & Padilla tapering research

Supports 5K, 10K, 21K, and 42K race preparation,
as well as general fitness/consistency goals.
"""

import math
from datetime import datetime, timedelta
from typing import Optional

from app.services.vdot import get_training_paces, seconds_to_pace, pace_to_seconds


# Phase definitions with relative volume and intensity
PHASES = {
    "base": {
        "name": "Base / Fundação",
        "focus": "Base aeróbia e prevenção de lesões",
        "volume_factor": 0.85,  # ramp up to 1.0
        "quality_sessions": 0,
        "workout_types": ["easy_run", "long_run", "recovery"],
    },
    "early_quality": {
        "name": "Qualidade Inicial",
        "focus": "Introdução de trabalho de qualidade",
        "volume_factor": 1.0,
        "quality_sessions": 1,
        "workout_types": ["easy_run", "long_run", "tempo", "strides", "fartlek", "recovery"],
    },
    "transition_quality": {
        "name": "Qualidade de Transição",
        "focus": "Intervalos e limiar",
        "volume_factor": 1.0,
        "quality_sessions": 2,
        "workout_types": ["easy_run", "long_run", "threshold", "intervals", "tempo", "recovery"],
    },
    "final_quality": {
        "name": "Qualidade Final",
        "focus": "Treinos específicos de prova",
        "volume_factor": 0.95,
        "quality_sessions": 2,
        "workout_types": ["easy_run", "long_run", "race_pace", "threshold", "intervals", "recovery"],
    },
    "taper": {
        "name": "Taper / Polimento",
        "focus": "Redução de volume, manutenção de qualidade",
        "volume_factor": 0.6,
        "quality_sessions": 1,
        "workout_types": ["easy_run", "strides", "race_pace", "recovery"],
    },
}

# How to distribute weeks across phases based on total plan length
def get_phase_distribution(total_weeks: int) -> dict:
    """Distribute weeks across training phases."""
    if total_weeks <= 8:
        return {
            "base": max(2, total_weeks // 4),
            "early_quality": max(1, total_weeks // 4),
            "transition_quality": max(1, total_weeks // 4),
            "final_quality": max(1, total_weeks // 8),
            "taper": max(1, min(2, total_weeks // 8)),
        }
    elif total_weeks <= 16:
        return {
            "base": max(3, total_weeks // 4),
            "early_quality": max(2, total_weeks // 5),
            "transition_quality": max(2, total_weeks // 5),
            "final_quality": max(2, total_weeks // 6),
            "taper": min(3, max(2, total_weeks // 8)),
        }
    else:
        return {
            "base": max(4, total_weeks // 4),
            "early_quality": max(3, total_weeks // 5),
            "transition_quality": max(3, total_weeks // 5),
            "final_quality": max(3, total_weeks // 6),
            "taper": min(3, max(2, total_weeks // 8)),
        }


def calculate_total_weeks(race_date: Optional[datetime] = None, goal_type: str = "consistency") -> int:
    """Calculate total training weeks based on race date or goal."""
    if race_date:
        weeks = max(4, (race_date - datetime.now()).days // 7)
        return min(24, weeks)
    return 12  # Default for consistency goals


def get_base_weekly_volume(experience_level: str, running_days: int, current_weekly_km: Optional[float] = None) -> float:
    """Calculate base weekly volume in km."""
    if current_weekly_km and current_weekly_km > 0:
        return current_weekly_km

    base_volumes = {
        "beginner": {3: 15, 4: 20, 5: 25, 6: 30},
        "intermediate": {3: 25, 4: 35, 5: 42, 6: 50},
        "advanced": {3: 35, 4: 50, 5: 60, 6: 75},
        "elite": {3: 45, 4: 60, 5: 80, 6: 100},
    }
    level_volumes = base_volumes.get(experience_level, base_volumes["intermediate"])
    return level_volumes.get(running_days, level_volumes.get(4, 35))


def is_deload_week(week_number: int) -> bool:
    """Check if this is a deload/recovery week (every 4th week)."""
    return week_number > 0 and week_number % 4 == 0


def generate_weekly_plan(
    vdot: float,
    experience_level: str,
    running_days: int,
    phase: str,
    week_number: int,
    total_weeks: int,
    base_volume_km: float,
    preferred_days: Optional[list] = None,
    blocked_days: Optional[list] = None,
    goal_distance: Optional[str] = None,
) -> dict:
    """
    Generate a single week's training plan.

    Returns a structured plan with workouts for each day.
    """
    paces = get_training_paces(vdot)
    phase_config = PHASES.get(phase, PHASES["base"])
    deload = is_deload_week(week_number)

    # Calculate this week's volume
    volume_factor = phase_config["volume_factor"]
    if deload:
        volume_factor *= 0.7  # 30% reduction for deload weeks

    # Progressive volume increase during base phase
    if phase == "base":
        phase_dist = get_phase_distribution(total_weeks)
        base_weeks = phase_dist["base"]
        week_in_phase = week_number % base_weeks if base_weeks > 0 else 0
        ramp = 0.8 + 0.2 * (week_in_phase / max(1, base_weeks - 1))
        volume_factor *= ramp

    weekly_volume = base_volume_km * volume_factor
    quality_sessions = phase_config["quality_sessions"]
    if deload:
        quality_sessions = max(0, quality_sessions - 1)

    # Determine available training days
    all_days = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
    blocked = set(blocked_days or [])
    available_days = [d for d in all_days if d not in blocked]

    if preferred_days:
        training_days = preferred_days[:running_days]
    else:
        # Default good training day patterns
        day_patterns = {
            3: ["tue", "thu", "sat"],
            4: ["tue", "thu", "sat", "sun"],
            5: ["tue", "wed", "thu", "sat", "sun"],
            6: ["mon", "tue", "wed", "thu", "sat", "sun"],
            7: all_days,
        }
        pattern = day_patterns.get(running_days, day_patterns[4])
        training_days = [d for d in pattern if d in available_days][:running_days]

    # Build workouts
    workouts = []
    remaining_volume = weekly_volume

    # Long run (always on weekend if possible)
    long_run_day = "sat" if "sat" in training_days else training_days[-1]
    long_run_km = round(weekly_volume * 0.30, 1)  # ~30% of weekly volume
    if phase == "taper":
        long_run_km = round(weekly_volume * 0.25, 1)

    easy_pace = paces["paces"]["easy"]

    workouts.append({
        "day": long_run_day,
        "type": "long_run",
        "emoji": "🔵",
        "name": "Long Run",
        "distance_km": long_run_km,
        "zone": "Z2",
        "pace": f"{easy_pace['min']}-{easy_pace['max']}/km",
        "duration_min": round(long_run_km * pace_to_seconds(easy_pace["max"]) / 60),
        "description": f"Corrida longa | {long_run_km} km | Z2 | Pace: {easy_pace['min']}-{easy_pace['max']}/km",
    })
    remaining_volume -= long_run_km

    # Quality sessions
    quality_days = [d for d in training_days if d != long_run_day]
    quality_workouts_added = 0

    if quality_sessions >= 1 and len(quality_days) >= 1 and phase != "base":
        q_day = quality_days[0]
        workout = _build_quality_workout_1(phase, vdot, paces, remaining_volume * 0.35, goal_distance)
        workout["day"] = q_day
        workouts.append(workout)
        remaining_volume -= workout["distance_km"]
        quality_workouts_added += 1

    if quality_sessions >= 2 and len(quality_days) >= 3 and phase not in ("base", "taper"):
        # Put second quality session with at least 1 day gap from first
        q_day_idx = min(2, len(quality_days) - 1)
        q_day = quality_days[q_day_idx]
        workout = _build_quality_workout_2(phase, vdot, paces, remaining_volume * 0.35, goal_distance)
        workout["day"] = q_day
        workouts.append(workout)
        remaining_volume -= workout["distance_km"]
        quality_workouts_added += 1

    # Fill remaining days with easy/recovery runs
    used_days = {w["day"] for w in workouts}
    easy_days = [d for d in training_days if d not in used_days]

    if easy_days:
        per_day_volume = max(3, remaining_volume / len(easy_days))
        for i, day in enumerate(easy_days):
            # Day after long run = recovery
            day_idx = all_days.index(day)
            long_run_idx = all_days.index(long_run_day)
            is_recovery = (day_idx == (long_run_idx + 1) % 7)

            if is_recovery:
                dist = round(min(per_day_volume * 0.7, 5), 1)
                workouts.append({
                    "day": day,
                    "type": "recovery",
                    "emoji": "🟡",
                    "name": "Recovery Run",
                    "distance_km": dist,
                    "zone": "Z1",
                    "pace": f"{easy_pace['max']}-{seconds_to_pace(pace_to_seconds(easy_pace['max']) + 30)}/km",
                    "duration_min": round(dist * (pace_to_seconds(easy_pace["max"]) + 15) / 60),
                    "description": f"Recovery | {dist} km | Z1 | Bem leve",
                })
            else:
                dist = round(min(per_day_volume, 10), 1)
                strides_note = ""
                if phase in ("early_quality", "transition_quality") and i == 0:
                    strides_note = " + 6x100m strides"
                workouts.append({
                    "day": day,
                    "type": "easy_run",
                    "emoji": "🟢",
                    "name": "Easy Run",
                    "distance_km": dist,
                    "zone": "Z2",
                    "pace": f"{easy_pace['min']}-{easy_pace['max']}/km",
                    "duration_min": round(dist * pace_to_seconds(easy_pace["max"]) / 60),
                    "description": f"Easy Run | {dist} km | Z2 | Pace: {easy_pace['min']}-{easy_pace['max']}/km{strides_note}",
                })

    # Sort workouts by day of week
    day_order = {d: i for i, d in enumerate(all_days)}
    workouts.sort(key=lambda w: day_order.get(w["day"], 99))

    # Calculate actual total volume
    actual_volume = sum(w["distance_km"] for w in workouts)

    # Build rest days
    rest_days = [d for d in all_days if d not in {w["day"] for w in workouts}]

    plan = {
        "week_number": week_number,
        "total_weeks": total_weeks,
        "phase": phase,
        "phase_name": phase_config["name"],
        "focus": phase_config["focus"],
        "deload": deload,
        "total_volume_km": round(actual_volume, 1),
        "workouts": workouts,
        "rest_days": rest_days,
    }

    return plan


def _build_quality_workout_1(phase: str, vdot: float, paces: dict, target_km: float, goal_distance: Optional[str] = None) -> dict:
    """Build the primary quality workout for the week."""
    threshold_pace = paces["paces"]["threshold"]["pace"]
    interval_pace = paces["paces"]["interval"]["pace"]
    easy_pace = paces["paces"]["easy"]
    race_pace = paces["paces"]["marathon"]["pace"]

    target_km = max(6, min(14, target_km))

    if phase == "early_quality":
        # Tempo run
        tempo_km = round(target_km * 0.5, 1)
        warmup = round((target_km - tempo_km) / 2, 1)
        return {
            "type": "tempo",
            "emoji": "🟠",
            "name": "Tempo Run",
            "distance_km": round(target_km, 1),
            "zone": "Z3-Z4",
            "pace": f"{threshold_pace}/km (bloco tempo)",
            "duration_min": round(target_km * pace_to_seconds(threshold_pace) / 60),
            "description": (
                f"Tempo Run | {round(target_km, 1)} km total\n"
                f"  → Aquec: {warmup}km fácil\n"
                f"  → {tempo_km}km @ {threshold_pace}/km (Z4)\n"
                f"  → Volta à calma: {warmup}km fácil"
            ),
            "details": {
                "warmup_km": warmup,
                "main_km": tempo_km,
                "main_pace": threshold_pace,
                "cooldown_km": warmup,
            }
        }

    elif phase == "transition_quality":
        # VO2max intervals
        reps = 5
        rep_distance = 1000  # meters
        warmup = 2.0
        cooldown = 2.0
        total = warmup + cooldown + (reps * rep_distance / 1000)
        return {
            "type": "intervals",
            "emoji": "🔴",
            "name": "Intervalos VO2max",
            "distance_km": round(total, 1),
            "zone": "Z5",
            "pace": f"{interval_pace}/km (intervalos)",
            "duration_min": round(total * pace_to_seconds(easy_pace["max"]) / 60 * 0.8),
            "description": (
                f"Intervalos | {round(total, 1)} km total\n"
                f"  → Aquec: {warmup}km fácil\n"
                f"  → {reps}x 1000m @ {interval_pace}/km (Z5) | Rec: 2min trote\n"
                f"  → Volta à calma: {cooldown}km fácil"
            ),
            "details": {
                "warmup_km": warmup,
                "reps": reps,
                "rep_distance_m": rep_distance,
                "rep_pace": interval_pace,
                "recovery": "2min trote",
                "cooldown_km": cooldown,
            }
        }

    elif phase == "final_quality":
        # Race-specific workout
        if goal_distance in ("42k", "21k"):
            # Marathon/HM pace blocks
            blocks = 3 if goal_distance == "42k" else 4
            block_km = 3 if goal_distance == "42k" else 2
            warmup = 2.0
            cooldown = 2.0
            total = warmup + cooldown + (blocks * block_km)
            return {
                "type": "race_pace",
                "emoji": "🎯",
                "name": "Race Pace",
                "distance_km": round(total, 1),
                "zone": "Z3-Z4",
                "pace": f"{race_pace}/km (blocos)",
                "duration_min": round(total * pace_to_seconds(race_pace) / 60),
                "description": (
                    f"Race Pace | {round(total, 1)} km total\n"
                    f"  → Aquec: {warmup}km fácil\n"
                    f"  → {blocks}x {block_km}km @ {race_pace}/km | Rec: 2min trote\n"
                    f"  → Volta à calma: {cooldown}km fácil"
                ),
                "details": {
                    "warmup_km": warmup,
                    "blocks": blocks,
                    "block_km": block_km,
                    "block_pace": race_pace,
                    "recovery": "2min trote",
                    "cooldown_km": cooldown,
                }
            }
        else:
            # 5K/10K - threshold intervals
            reps = 4
            warmup = 2.0
            cooldown = 2.0
            total = warmup + cooldown + reps * 1.6
            return {
                "type": "threshold",
                "emoji": "🔴",
                "name": "Threshold Intervals",
                "distance_km": round(total, 1),
                "zone": "Z4",
                "pace": f"{threshold_pace}/km",
                "duration_min": round(total * pace_to_seconds(threshold_pace) / 60 * 0.85),
                "description": (
                    f"Threshold | {round(total, 1)} km total\n"
                    f"  → Aquec: {warmup}km fácil\n"
                    f"  → {reps}x 1600m @ {threshold_pace}/km (Z4) | Rec: 1min\n"
                    f"  → Volta à calma: {cooldown}km fácil"
                ),
                "details": {
                    "warmup_km": warmup,
                    "reps": reps,
                    "rep_distance_m": 1600,
                    "rep_pace": threshold_pace,
                    "recovery": "1min",
                    "cooldown_km": cooldown,
                }
            }

    elif phase == "taper":
        # Short race-pace sharpening
        warmup = 2.0
        cooldown = 2.0
        total = warmup + cooldown + 3
        return {
            "type": "race_pace",
            "emoji": "🎯",
            "name": "Sharpening",
            "distance_km": round(total, 1),
            "zone": "Z4",
            "pace": f"{threshold_pace}/km",
            "duration_min": round(total * pace_to_seconds(threshold_pace) / 60 * 0.9),
            "description": (
                f"Sharpening | {round(total, 1)} km total\n"
                f"  → Aquec: {warmup}km fácil\n"
                f"  → 3km progressivo até {threshold_pace}/km\n"
                f"  → Volta à calma: {cooldown}km fácil + 4x100m strides"
            ),
        }

    # Fallback - tempo
    return {
        "type": "tempo",
        "emoji": "🟠",
        "name": "Tempo Run",
        "distance_km": round(target_km, 1),
        "zone": "Z3-Z4",
        "pace": f"{threshold_pace}/km",
        "duration_min": round(target_km * pace_to_seconds(threshold_pace) / 60),
        "description": f"Tempo Run | {round(target_km, 1)} km | Z3-Z4",
    }


def _build_quality_workout_2(phase: str, vdot: float, paces: dict, target_km: float, goal_distance: Optional[str] = None) -> dict:
    """Build the secondary quality workout for the week."""
    threshold_pace = paces["paces"]["threshold"]["pace"]
    interval_pace = paces["paces"]["interval"]["pace"]
    easy_pace = paces["paces"]["easy"]

    target_km = max(6, min(12, target_km))

    if phase == "transition_quality":
        # Threshold cruise intervals
        reps = 4
        rep_min = 8
        warmup = 2.0
        cooldown = 2.0
        main_km = reps * (rep_min * pace_to_seconds(threshold_pace) / 60) / 60 * pace_to_seconds(threshold_pace)
        # Simplify: ~8 min at threshold pace per rep
        rep_km = round(rep_min / (pace_to_seconds(threshold_pace) / 60), 1)
        total = warmup + cooldown + reps * rep_km
        return {
            "type": "threshold",
            "emoji": "🟠",
            "name": "Cruise Intervals",
            "distance_km": round(min(total, target_km + 2), 1),
            "zone": "Z4",
            "pace": f"{threshold_pace}/km",
            "duration_min": round(target_km * pace_to_seconds(easy_pace["max"]) / 60 * 0.85),
            "description": (
                f"Cruise Intervals | ~{round(min(total, target_km + 2), 1)} km total\n"
                f"  → Aquec: {warmup}km fácil\n"
                f"  → {reps}x {rep_min}min @ {threshold_pace}/km (Z4) | Rec: 2min\n"
                f"  → Volta à calma: {cooldown}km fácil"
            ),
        }

    elif phase == "final_quality":
        # Fartlek or tempo
        warmup = 2.0
        cooldown = 2.0
        main_km = max(3, target_km - warmup - cooldown)
        return {
            "type": "fartlek",
            "emoji": "🟠",
            "name": "Fartlek",
            "distance_km": round(target_km, 1),
            "zone": "Z2-Z4",
            "pace": "variado",
            "duration_min": round(target_km * pace_to_seconds(easy_pace["max"]) / 60 * 0.9),
            "description": (
                f"Fartlek | {round(target_km, 1)} km total\n"
                f"  → Aquec: {warmup}km fácil\n"
                f"  → {round(main_km, 1)}km alternando:\n"
                f"    2min forte (Z4) + 2min fácil (Z2)\n"
                f"  → Volta à calma: {cooldown}km fácil"
            ),
        }

    # Fallback
    return {
        "type": "easy_run",
        "emoji": "🟢",
        "name": "Easy Run",
        "distance_km": round(target_km, 1),
        "zone": "Z2",
        "pace": f"{easy_pace['min']}-{easy_pace['max']}/km",
        "duration_min": round(target_km * pace_to_seconds(easy_pace["max"]) / 60),
        "description": f"Easy Run | {round(target_km, 1)} km | Z2",
    }


def get_current_phase(week_number: int, total_weeks: int) -> str:
    """Determine the current training phase based on week number."""
    dist = get_phase_distribution(total_weeks)
    cumulative = 0
    for phase_key in ["base", "early_quality", "transition_quality", "final_quality", "taper"]:
        cumulative += dist[phase_key]
        if week_number <= cumulative:
            return phase_key
    return "taper"


def format_plan_message(plan: dict) -> str:
    """Format a weekly plan as a WhatsApp message."""
    day_names = {
        "mon": "Segunda", "tue": "Terça", "wed": "Quarta",
        "thu": "Quinta", "fri": "Sexta", "sat": "Sábado", "sun": "Domingo"
    }

    deload_tag = " (Semana de descarga 🔄)" if plan.get("deload") else ""

    lines = [
        f"📋 *Seu plano da semana* - Semana {plan['week_number']}/{plan['total_weeks']} ({plan['phase_name']}){deload_tag}",
        "",
        f"📊 Volume alvo: {plan['total_volume_km']} km | Foco: {plan['focus']}",
        "",
    ]

    for workout in plan["workouts"]:
        day_name = day_names.get(workout["day"], workout["day"])
        lines.append(f"{day_name} {workout['emoji']} *{workout['name']}*")
        lines.append(f"  → {workout['description']}")
        lines.append("")

    if plan.get("rest_days"):
        rest_names = [day_names.get(d, d) for d in plan["rest_days"]]
        lines.append(f"🛌 Descanso: {', '.join(rest_names)}")
        lines.append("")

    # Add weekly tip
    tips = {
        "base": "💡 Dica: Nas corridas fáceis, mantenha um ritmo de conversa. Se não consegue falar frases completas, está rápido demais!",
        "early_quality": "💡 Dica: Os strides são acelerações suaves de 100m. Não são sprints! Foco na técnica e cadência.",
        "transition_quality": "💡 Dica: Nos intervalos, respeite o tempo de recuperação. Ele é tão importante quanto o esforço!",
        "final_quality": "💡 Dica: Nos treinos de race pace, foque em manter o ritmo estável. Consistência > velocidade.",
        "taper": "💡 Dica: É normal sentir-se inquieto no taper. Confie no processo — seu corpo está se recuperando e ficando mais forte!",
    }
    lines.append(tips.get(plan["phase"], tips["base"]))
    lines.append("")
    lines.append("Boa semana de treinos! 💪")

    return "\n".join(lines)
