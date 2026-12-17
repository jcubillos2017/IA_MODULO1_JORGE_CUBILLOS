from datetime import datetime, timedelta
from pydantic import BaseModel


class TicketAdminOut(BaseModel):
    id: int
    ticket_number: int
    solicitante: str
    propietario: str | None
    prioridad: str
    category_l1: str | None
    category_l2: str | None
    category_l3: str | None
    category_inferida: bool
    incident_txt: str | None
    creation_time: datetime
    closing_time: datetime | None

    class Config:
        from_attributes = True


class TicketGerenciaOut(BaseModel):
    """Sin PII: no incluye 'solicitante' ni 'incident_txt' libre."""
    id: int
    ticket_number: int
    propietario: str | None
    prioridad: str
    category_l1: str | None
    category_l2: str | None
    creation_time: datetime
    closing_time: datetime | None

    class Config:
        from_attributes = True


class CorregirCategoriaRequest(BaseModel):
    nueva_categoria: str
    agregar_regla: bool = False
    keyword_sugerida: str | None = None


class CorregirCierreRequest(BaseModel):
    closing_time: datetime


class CargaOut(BaseModel):
    source_email_id: str
    total_tickets: int
    fecha_min: datetime
    fecha_max: datetime


class EliminarCargaRequest(BaseModel):
    source_email_id: str