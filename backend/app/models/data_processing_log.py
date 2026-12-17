from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func

from app.models.base import Base


class DataProcessingLog(Base):
    """Auditoría exigida por la Ley 21.719 - trazabilidad de tratamiento de datos."""
    __tablename__ = "data_processing_log"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    action = Column(String(50), nullable=False)   # 'view_pii', 'export', 'ai_generation', 'reset_password_admin', 'correccion_categoria'
    resource = Column(String(255))
    ip_address = Column(String(45), nullable=True)  # IPv4/IPv6 en texto
    created_at = Column(DateTime(timezone=True), server_default=func.now())
