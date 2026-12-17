"""
Sin inicio de sesión: la aplicación no pide credenciales.

Todas las solicitudes se atribuyen al usuario Admin por defecto (creado en
cada arranque por app/db/bootstrap.py). Así se mantienen funcionando los
chequeos de rol y la auditoría (data_processing_log.user_id).
"""
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
from app.models.enums import Role


def get_current_user(db: Session = Depends(get_db)) -> User:
    user = (
        db.query(User).filter_by(email=settings.DEFAULT_ADMIN_EMAIL, activo=True).first()
        or db.query(User).filter_by(role=Role.ADMIN, activo=True).order_by(User.id).first()
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No hay un usuario Admin activo (la BD temporal se recrea al reiniciar el backend)",
        )
    return user


def get_current_user_id(user: User = Depends(get_current_user)) -> int:
    return user.id


def require_role(*allowed_roles: Role):
    def dependency(user: User = Depends(get_current_user)):
        if user.role not in allowed_roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tiene permisos para este recurso")
        return user
    return dependency
