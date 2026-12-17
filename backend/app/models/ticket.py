from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, func

from app.models.base import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True)
    ticket_number = Column(Integer, nullable=False, unique=True, index=True)

    solicitante = Column(String(150), nullable=False)
    solicitante_hash = Column(String(64), nullable=False, index=True)  # SHA-256, agregados sin exponer nombre

    prioridad = Column(String(20), nullable=False, index=True)

    category_l1 = Column(String(150), index=True)
    category_l2 = Column(String(150))
    category_l3 = Column(String(150))
    category_inferida = Column(Boolean, nullable=False, default=False)
    category_corregida_manualmente = Column(Boolean, nullable=False, default=False)

    incident_txt = Column(Text)
    propietario = Column(String(150), nullable=True, index=True)

    creation_time = Column(DateTime(timezone=False), nullable=False, index=True)
    closing_time = Column(DateTime(timezone=False))

    source_email_id = Column(String(255))  # trazabilidad: correo o "manual:<usuario>:<archivo>"

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    @property
    def tiempo_atencion(self):
        if self.closing_time is None:
            return None
        return self.closing_time - self.creation_time
