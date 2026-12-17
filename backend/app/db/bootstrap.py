"""
Inicialización de la base de datos temporal.

En cada arranque: elimina todas las tablas, las vuelve a crear a partir de
los modelos SQLAlchemy y carga los datos semilla (usuarios iniciales, sin
contraseña: la aplicación no tiene inicio de sesión), de modo que funciona
sin pasos manuales.
"""
from sqlalchemy import MetaData

from app.core.config import settings
from app.db.session import SessionLocal, engine, DB_PATH
from app.models import Base, User
from app.models.enums import Role


def recrear_esquema() -> None:
    # Se eliminan TODAS las tablas existentes en el archivo (también las que
    # ya no tienen modelo, p. ej. de versiones anteriores) y se recrea el esquema.
    existentes = MetaData()
    existentes.reflect(bind=engine)
    existentes.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def sembrar_datos() -> None:
    semillas = [
        (settings.DEFAULT_ADMIN_EMAIL, Role.ADMIN),
        (settings.DEFAULT_GERENCIA_EMAIL, Role.GERENCIA),
    ]
    db = SessionLocal()
    try:
        for email, rol in semillas:
            if not email or db.query(User).filter_by(email=email).first():
                continue
            db.add(User(email=email, role=rol))
        db.commit()
    finally:
        db.close()


def inicializar_bd() -> None:
    recrear_esquema()
    sembrar_datos()
    print(f"[db] Base de datos temporal SQLite recreada en: {DB_PATH}")
