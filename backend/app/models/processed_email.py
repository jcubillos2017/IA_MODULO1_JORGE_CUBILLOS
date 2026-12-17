from sqlalchemy import Column, Integer, String, DateTime, Boolean, func

from app.models.base import Base


class ProcessedEmail(Base):
    __tablename__ = "processed_emails"

    id = Column(Integer, primary_key=True)
    message_id = Column(String(255), unique=True, nullable=False, index=True)
    attachment_hash = Column(String(64), nullable=False)
    sender_verified = Column(Boolean, default=False)
    tickets_inserted = Column(Integer, default=0)
    processed_at = Column(DateTime(timezone=True), server_default=func.now())
