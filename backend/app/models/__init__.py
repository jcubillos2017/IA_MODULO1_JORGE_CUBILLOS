"""
Models package initialization.
Se importan todos los modelos aquí para que Alembic los detecte
correctamente en el autogenerate de migraciones.
"""
from app.models.base import Base
from app.models.user import User
from app.models.ticket import Ticket
from app.models.processed_email import ProcessedEmail
from app.models.category_keyword import CategoryKeyword
from app.models.data_processing_log import DataProcessingLog
from app.models.propietario import Propietario

__all__ = [
    "Base", "User", "Ticket",
    "ProcessedEmail", "CategoryKeyword", "DataProcessingLog", "Propietario",
]
