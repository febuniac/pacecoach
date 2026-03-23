from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON, ForeignKey
from sqlalchemy.sql import func

from app.core.database import Base


class WeeklyPlan(Base):
    __tablename__ = "weekly_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    week_number = Column(Integer, nullable=False)
    phase = Column(String, nullable=False)
    total_volume_km = Column(Float, nullable=True)
    focus = Column(String, nullable=True)

    # The full plan as structured data
    plan_data = Column(JSON, nullable=True)
    # The formatted message sent to the user
    plan_message = Column(Text, nullable=True)

    sent = Column(Integer, default=0)  # 0=not sent, 1=sent
    sent_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, server_default=func.now())
