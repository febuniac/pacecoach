"""
NutritionPlan model for PaceCoach.

Stores user-uploaded nutrition plans (parsed from PDF) and reminder preferences.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.sql import func

from app.core.database import Base


class NutritionPlan(Base):
    __tablename__ = "nutrition_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Plan content
    plan_text = Column(Text, nullable=False)  # Full parsed text from PDF
    plan_summary = Column(Text, nullable=True)  # AI-generated summary
    meals = Column(JSON, nullable=True)  # Structured meal data

    # Metadata
    file_name = Column(String, nullable=True)
    active = Column(Boolean, default=True)

    # Reminder preferences
    reminders_enabled = Column(Boolean, default=True)
    reminder_times = Column(JSON, nullable=True)  # e.g. {"shot_matinal": "06:30", ...}

    # Timestamps
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
