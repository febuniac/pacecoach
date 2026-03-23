from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, JSON, Text
from sqlalchemy.sql import func

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    whatsapp_number = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=True)

    # Running profile
    experience_level = Column(String, nullable=True)  # beginner, intermediate, advanced
    weekly_km = Column(Float, nullable=True)
    running_days_per_week = Column(Integer, nullable=True)
    preferred_days = Column(JSON, nullable=True)  # e.g. ["tue", "wed", "thu", "sat"]
    blocked_days = Column(JSON, nullable=True)  # e.g. ["mon"]

    # VDOT & Paces
    vdot = Column(Float, nullable=True)
    reference_race_distance = Column(String, nullable=True)  # "5K", "10K", "21K", "42K"
    reference_race_time_seconds = Column(Integer, nullable=True)
    easy_pace_min = Column(String, nullable=True)  # "5:35"
    easy_pace_max = Column(String, nullable=True)  # "6:07"
    marathon_pace = Column(String, nullable=True)
    threshold_pace = Column(String, nullable=True)
    interval_pace = Column(String, nullable=True)
    repetition_pace = Column(String, nullable=True)

    # Goal
    goal_type = Column(String, nullable=True)  # "complete_distance", "improve_pace", "consistency", "race_prep"
    goal_distance = Column(String, nullable=True)  # "5K", "10K", "21K", "42K"
    goal_race_name = Column(String, nullable=True)
    goal_race_date = Column(DateTime, nullable=True)

    # Health
    health_notes = Column(Text, nullable=True)

    # Subscription
    subscription_plan = Column(String, default="free")  # "free", "pro"
    stripe_customer_id = Column(String, nullable=True)
    stripe_subscription_id = Column(String, nullable=True)

    # Garmin
    garmin_connected = Column(Boolean, default=False)
    garmin_oauth_token = Column(String, nullable=True)

    # Onboarding state
    onboarding_step = Column(Integer, default=0)
    onboarding_complete = Column(Boolean, default=False)

    # Training plan state
    current_phase = Column(String, nullable=True)  # "base", "early_quality", "transition_quality", "final_quality", "taper"
    current_week = Column(Integer, default=0)
    total_weeks = Column(Integer, nullable=True)
    plan_start_date = Column(DateTime, nullable=True)

    # Timestamps
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    last_message_at = Column(DateTime, nullable=True)
