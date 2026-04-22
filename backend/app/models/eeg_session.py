from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class EEGSession(Base):
    __tablename__ = "eeg_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    # motor_imagery_left / motor_imagery_right / free
    analysis_type = Column(String, nullable=False)
    status = Column(String, default="completed")
    duration_seconds = Column(Integer, default=0)
    # Left / Right
    classification_result = Column(String, nullable=True)
    confidence_score = Column(Float, nullable=True)
    raw_score = Column(Float, nullable=True)
    notes = Column(String, nullable=True)
    eeg_data = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="sessions")
