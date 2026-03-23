from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.sql import func

from app.core.database import Base


class Workout(Base):
    __tablename__ = "workouts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Plan context
    week_number = Column(Integer, nullable=True)
    day_of_week = Column(String, nullable=True)  # "mon", "tue", etc.
    phase = Column(String, nullable=True)

    # Workout details (planned)
    workout_type = Column(String, nullable=False)  # "easy_run", "long_run", "intervals", "tempo", "threshold", "fartlek", "recovery", "strides", "race_pace", "rest"
    description = Column(Text, nullable=True)
    planned_distance_km = Column(Float, nullable=True)
    planned_duration_min = Column(Integer, nullable=True)
    planned_pace = Column(String, nullable=True)
    planned_zone = Column(String, nullable=True)
    workout_details = Column(JSON, nullable=True)  # structured intervals, etc.

    # Execution (actual)
    completed = Column(Boolean, default=False)
    actual_distance_km = Column(Float, nullable=True)
    actual_duration_min = Column(Float, nullable=True)
    actual_pace = Column(String, nullable=True)
    actual_avg_hr = Column(Integer, nullable=True)

    # Check-in data
    pse = Column(Integer, nullable=True)  # 1-10
    checkin_notes = Column(Text, nullable=True)
    pain_reported = Column(Boolean, default=False)
    pain_location = Column(String, nullable=True)

    # Garmin data
    garmin_activity_id = Column(String, nullable=True)
    garmin_data = Column(JSON, nullable=True)

    # Dates
    planned_date = Column(DateTime, nullable=True)
    completed_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
