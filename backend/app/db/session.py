"""
Base de datos temporal: SQLite en un archivo de la carpeta temporal del SO.

No requiere ningún servidor externo. El esquema se elimina y se recrea en
cada arranque del backend (ver app/db/bootstrap.py), por lo que los datos
se pierden al reiniciar. Se usa archivo en vez de ":memory:" para que las
distintas conexiones/hilos de FastAPI (threadpool, scheduler) compartan la
misma base de forma segura.
"""
import os
import tempfile
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.core.config import settings


def _ruta_bd_temporal() -> Path:
    if settings.TEMP_DB_PATH:
        return Path(settings.TEMP_DB_PATH)
    return Path(tempfile.gettempdir()) / "infosoporte_temp.db"


DB_PATH = _ruta_bd_temporal()
DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False, "timeout": 30},
)


@event.listens_for(engine, "connect")
def _configurar_sqlite(dbapi_connection, _connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
