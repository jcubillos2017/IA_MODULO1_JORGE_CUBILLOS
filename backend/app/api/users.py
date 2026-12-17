from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import require_role, get_current_user_id
from app.models.enums import Role
from app.models.user import User
from app.models.data_processing_log import DataProcessingLog
from app.schemas.user import UserOut
from app.db.session import get_db

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserOut])
def listar_usuarios(db: Session = Depends(get_db), _=Depends(require_role(Role.ADMIN))):
    return db.query(User).all()


@router.patch("/{user_id}/desactivar", status_code=204)
def desactivar_usuario(
    user_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id),
    _=Depends(require_role(Role.ADMIN)),
):
    usuario = db.query(User).filter_by(id=user_id).first()
    if not usuario:
        raise HTTPException(404, "Usuario no encontrado")

    if usuario.role == Role.ADMIN:
        admins_activos = db.query(User).filter_by(role=Role.ADMIN, activo=True).count()
        if admins_activos <= 1:
            raise HTTPException(409, "No se puede desactivar: quedaría el sistema sin ningún Admin activo.")

    usuario.activo = False
    db.add(DataProcessingLog(
        user_id=current_user_id,
        action="desactivar_usuario",
        resource=f"user:{user_id}",
    ))
    db.commit()
