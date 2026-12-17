from sqlalchemy import Column, Integer, String, Boolean, DateTime, func

from app.models.base import Base


class Propietario(Base):
    """
    Maestro de técnicos. Se auto-alimenta desde la ingesta de Excel (get-or-create
    por nombre) - no requiere que el Admin lo cargue a mano, pero queda disponible
    para gestión/consulta desde la UI (ej. detectar variaciones de un mismo nombre).
    """
    __tablename__ = "propietarios"

    id = Column(Integer, primary_key=True)
    nombre = Column(String(150), nullable=False, unique=True, index=True)
    activo = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())