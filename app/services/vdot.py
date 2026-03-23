"""
VDOT Calculator based on Jack Daniels' Running Formula.

VDOT is a measure of running ability that allows us to calculate
appropriate training paces for different workout types.

Reference: Daniels' Running Formula, 4th Edition
"""

import math
from typing import Optional

# VDOT lookup table: maps VDOT values to race times (in seconds) and training paces (sec/km)
# Based on Jack Daniels' tables
VDOT_TABLE = {
    30: {"5k": 1860, "10k": 3900, "21k": 8640, "42k": 18000,
         "easy_min": 468, "easy_max": 510, "marathon": 429, "threshold": 396, "interval": 366, "repetition": 342},
    31: {"5k": 1800, "10k": 3768, "21k": 8340, "42k": 17400,
         "easy_min": 456, "easy_max": 498, "marathon": 414, "threshold": 384, "interval": 354, "repetition": 330},
    32: {"5k": 1740, "10k": 3648, "21k": 8100, "42k": 16860,
         "easy_min": 444, "easy_max": 486, "marathon": 402, "threshold": 372, "interval": 342, "repetition": 318},
    33: {"5k": 1686, "10k": 3534, "21k": 7860, "42k": 16380,
         "easy_min": 432, "easy_max": 474, "marathon": 390, "threshold": 360, "interval": 330, "repetition": 306},
    34: {"5k": 1632, "10k": 3426, "21k": 7620, "42k": 15900,
         "easy_min": 420, "easy_max": 462, "marathon": 378, "threshold": 348, "interval": 318, "repetition": 294},
    35: {"5k": 1584, "10k": 3318, "21k": 7380, "42k": 15420,
         "easy_min": 408, "easy_max": 450, "marathon": 366, "threshold": 336, "interval": 312, "repetition": 288},
    36: {"5k": 1536, "10k": 3216, "21k": 7140, "42k": 14940,
         "easy_min": 396, "easy_max": 438, "marathon": 354, "threshold": 330, "interval": 306, "repetition": 282},
    37: {"5k": 1488, "10k": 3120, "21k": 6960, "42k": 14520,
         "easy_min": 390, "easy_max": 426, "marathon": 348, "threshold": 324, "interval": 300, "repetition": 276},
    38: {"5k": 1446, "10k": 3024, "21k": 6720, "42k": 14100,
         "easy_min": 378, "easy_max": 414, "marathon": 336, "threshold": 312, "interval": 288, "repetition": 270},
    39: {"5k": 1404, "10k": 2940, "21k": 6540, "42k": 13740,
         "easy_min": 372, "easy_max": 408, "marathon": 330, "threshold": 306, "interval": 282, "repetition": 264},
    40: {"5k": 1362, "10k": 2856, "21k": 6360, "42k": 13380,
         "easy_min": 366, "easy_max": 396, "marathon": 318, "threshold": 300, "interval": 276, "repetition": 258},
    41: {"5k": 1320, "10k": 2772, "21k": 6180, "42k": 13020,
         "easy_min": 360, "easy_max": 390, "marathon": 312, "threshold": 294, "interval": 270, "repetition": 252},
    42: {"5k": 1284, "10k": 2694, "21k": 6000, "42k": 12660,
         "easy_min": 354, "easy_max": 384, "marathon": 306, "threshold": 288, "interval": 264, "repetition": 246},
    43: {"5k": 1248, "10k": 2616, "21k": 5820, "42k": 12360,
         "easy_min": 348, "easy_max": 378, "marathon": 300, "threshold": 282, "interval": 258, "repetition": 240},
    44: {"5k": 1212, "10k": 2544, "21k": 5700, "42k": 12060,
         "easy_min": 342, "easy_max": 372, "marathon": 294, "threshold": 276, "interval": 252, "repetition": 234},
    45: {"5k": 1176, "10k": 2472, "21k": 5520, "42k": 11760,
         "easy_min": 335, "easy_max": 367, "marathon": 305, "threshold": 284, "interval": 260, "repetition": 242},
    46: {"5k": 1146, "10k": 2406, "21k": 5400, "42k": 11460,
         "easy_min": 330, "easy_max": 360, "marathon": 294, "threshold": 276, "interval": 252, "repetition": 234},
    47: {"5k": 1116, "10k": 2340, "21k": 5220, "42k": 11160,
         "easy_min": 324, "easy_max": 354, "marathon": 288, "threshold": 270, "interval": 246, "repetition": 228},
    48: {"5k": 1086, "10k": 2280, "21k": 5100, "42k": 10920,
         "easy_min": 318, "easy_max": 348, "marathon": 282, "threshold": 264, "interval": 240, "repetition": 222},
    49: {"5k": 1056, "10k": 2220, "21k": 4980, "42k": 10680,
         "easy_min": 312, "easy_max": 342, "marathon": 276, "threshold": 258, "interval": 234, "repetition": 216},
    50: {"5k": 1032, "10k": 2160, "21k": 4860, "42k": 10380,
         "easy_min": 306, "easy_max": 336, "marathon": 270, "threshold": 252, "interval": 228, "repetition": 210},
    51: {"5k": 1002, "10k": 2106, "21k": 4740, "42k": 10140,
         "easy_min": 300, "easy_max": 330, "marathon": 264, "threshold": 246, "interval": 222, "repetition": 210},
    52: {"5k": 978, "10k": 2052, "21k": 4620, "42k": 9900,
         "easy_min": 300, "easy_max": 324, "marathon": 258, "threshold": 240, "interval": 222, "repetition": 204},
    53: {"5k": 954, "10k": 2004, "21k": 4500, "42k": 9660,
         "easy_min": 294, "easy_max": 318, "marathon": 252, "threshold": 240, "interval": 216, "repetition": 204},
    54: {"5k": 930, "10k": 1956, "21k": 4380, "42k": 9480,
         "easy_min": 288, "easy_max": 312, "marathon": 252, "threshold": 234, "interval": 216, "repetition": 198},
    55: {"5k": 906, "10k": 1908, "21k": 4260, "42k": 9240,
         "easy_min": 282, "easy_max": 312, "marathon": 246, "threshold": 228, "interval": 210, "repetition": 198},
    56: {"5k": 888, "10k": 1860, "21k": 4200, "42k": 9060,
         "easy_min": 282, "easy_max": 306, "marathon": 240, "threshold": 228, "interval": 210, "repetition": 192},
    57: {"5k": 864, "10k": 1818, "21k": 4080, "42k": 8820,
         "easy_min": 276, "easy_max": 300, "marathon": 240, "threshold": 222, "interval": 204, "repetition": 192},
    58: {"5k": 846, "10k": 1776, "21k": 3960, "42k": 8640,
         "easy_min": 270, "easy_max": 300, "marathon": 234, "threshold": 222, "interval": 204, "repetition": 186},
    59: {"5k": 828, "10k": 1740, "21k": 3900, "42k": 8460,
         "easy_min": 270, "easy_max": 294, "marathon": 228, "threshold": 216, "interval": 198, "repetition": 186},
    60: {"5k": 810, "10k": 1698, "21k": 3780, "42k": 8280,
         "easy_min": 264, "easy_max": 288, "marathon": 228, "threshold": 216, "interval": 198, "repetition": 180},
    65: {"5k": 738, "10k": 1548, "21k": 3420, "42k": 7500,
         "easy_min": 246, "easy_max": 270, "marathon": 210, "threshold": 198, "interval": 180, "repetition": 168},
    70: {"5k": 672, "10k": 1416, "21k": 3120, "42k": 6840,
         "easy_min": 228, "easy_max": 252, "marathon": 198, "threshold": 186, "interval": 168, "repetition": 156},
}

# Race distances in km
RACE_DISTANCES = {
    "5k": 5.0,
    "10k": 10.0,
    "21k": 21.0975,
    "42k": 42.195,
}


def seconds_to_pace(seconds_per_km: int) -> str:
    """Convert seconds per km to pace string like '5:35'."""
    minutes = seconds_per_km // 60
    secs = seconds_per_km % 60
    return f"{minutes}:{secs:02d}"


def pace_to_seconds(pace_str: str) -> int:
    """Convert pace string like '5:35' to seconds per km."""
    parts = pace_str.split(":")
    return int(parts[0]) * 60 + int(parts[1])


def seconds_to_time(total_seconds: int) -> str:
    """Convert total seconds to time string like '1:45:30' or '25:30'."""
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def time_to_seconds(time_str: str) -> int:
    """Convert time string like '1:45:30' or '25:30' or '55' to seconds."""
    parts = time_str.strip().split(":")
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    elif len(parts) == 2:
        return int(parts[0]) * 60 + int(parts[1])
    else:
        return int(parts[0]) * 60  # assume minutes


def calculate_vdot(distance: str, time_seconds: int) -> float:
    """
    Calculate VDOT from a race result.

    Uses interpolation between known VDOT table values.
    """
    distance_key = distance.lower().replace(" ", "")

    if distance_key not in RACE_DISTANCES:
        raise ValueError(f"Unknown distance: {distance}. Use 5k, 10k, 21k, or 42k.")

    # Find the two closest VDOT values by race time
    sorted_vdots = sorted(VDOT_TABLE.keys())
    best_vdot = sorted_vdots[0]
    best_diff = float("inf")

    for v in sorted_vdots:
        table_time = VDOT_TABLE[v].get(distance_key)
        if table_time is None:
            continue
        diff = abs(table_time - time_seconds)
        if diff < best_diff:
            best_diff = diff
            best_vdot = v

    # Try to interpolate between adjacent VDOT values
    idx = sorted_vdots.index(best_vdot)
    if idx > 0 and idx < len(sorted_vdots) - 1:
        lower_v = sorted_vdots[idx - 1]
        upper_v = sorted_vdots[idx + 1]
        lower_time = VDOT_TABLE[lower_v][distance_key]
        upper_time = VDOT_TABLE[upper_v][distance_key]
        center_time = VDOT_TABLE[best_vdot][distance_key]

        if time_seconds >= center_time:
            # Between best_vdot and lower (slower = lower VDOT)
            if lower_time != center_time:
                fraction = (time_seconds - center_time) / (lower_time - center_time)
                return round(best_vdot - fraction * (best_vdot - lower_v), 1)
        else:
            # Between best_vdot and upper (faster = higher VDOT)
            if center_time != upper_time:
                fraction = (center_time - time_seconds) / (center_time - upper_time)
                return round(best_vdot + fraction * (upper_v - best_vdot), 1)

    return float(best_vdot)


def get_training_paces(vdot_value: float) -> dict:
    """
    Get training paces for a given VDOT value.

    Returns paces in both seconds/km and formatted strings.
    """
    sorted_vdots = sorted(VDOT_TABLE.keys())

    # Find closest VDOT in table
    closest = min(sorted_vdots, key=lambda v: abs(v - vdot_value))

    # Try to interpolate
    idx = sorted_vdots.index(closest)
    data = VDOT_TABLE[closest]

    if vdot_value != closest and idx > 0 and idx < len(sorted_vdots) - 1:
        if vdot_value > closest:
            other = VDOT_TABLE[sorted_vdots[idx + 1]]
            fraction = (vdot_value - closest) / (sorted_vdots[idx + 1] - closest)
        else:
            other = VDOT_TABLE[sorted_vdots[idx - 1]]
            fraction = (closest - vdot_value) / (closest - sorted_vdots[idx - 1])

        interpolated = {}
        for key in ["easy_min", "easy_max", "marathon", "threshold", "interval", "repetition"]:
            interpolated[key] = int(data[key] + fraction * (other[key] - data[key]))
        data = {**data, **interpolated}

    return {
        "vdot": round(vdot_value, 1),
        "paces": {
            "easy": {
                "min": seconds_to_pace(data["easy_min"]),
                "max": seconds_to_pace(data["easy_max"]),
                "description": "Corrida fácil, conversa confortável"
            },
            "marathon": {
                "pace": seconds_to_pace(data["marathon"]),
                "description": "Ritmo de maratona"
            },
            "threshold": {
                "pace": seconds_to_pace(data["threshold"]),
                "description": "Ritmo de limiar (~60min sustentável)"
            },
            "interval": {
                "pace": seconds_to_pace(data["interval"]),
                "description": "Ritmo VO2max (~12min sustentável)"
            },
            "repetition": {
                "pace": seconds_to_pace(data["repetition"]),
                "description": "Ritmo de velocidade pura"
            }
        },
        "race_predictions": {
            "5k": seconds_to_time(data["5k"]),
            "10k": seconds_to_time(data["10k"]),
            "21k": seconds_to_time(data["21k"]),
            "42k": seconds_to_time(data["42k"]),
        }
    }


def determine_experience_level(vdot: float, weekly_km: Optional[float] = None) -> str:
    """Determine runner experience level from VDOT and/or weekly volume."""
    if vdot < 35:
        return "beginner"
    elif vdot < 45:
        return "intermediate"
    elif vdot < 55:
        return "advanced"
    else:
        return "elite"
