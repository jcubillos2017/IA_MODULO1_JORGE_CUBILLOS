from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.dependencies import require_role
from app.models.enums import Role
from app.models.category_keyword import CategoryKeyword
from app.db.session import get_db

router = APIRouter(prefix="/category-keywords", tags=["category-keywords"])


class ReglaOrden(BaseModel):
    id: int
    prioridad_regla: int


class ReordenarRequest(BaseModel):
    orden: list[ReglaOrden]


class CrearReglaRequest(BaseModel):
    keyword: str
    category_l1: str


@router.get("")
def listar_reglas(db: Session = Depends(get_db), _=Depends(require_role(Role.ADMIN))):
    return db.query(CategoryKeyword).order_by(CategoryKeyword.prioridad_regla).all()


@router.put("/reordenar")
def reordenar_reglas(
    body: ReordenarRequest,
    db: Session = Depends(get_db),
    _=Depends(require_role(Role.ADMIN)),
):
    ids_enviados = {r.id for r in body.orden}
    reglas_db = db.query(CategoryKeyword).filter(CategoryKeyword.id.in_(ids_enviados)).all()

    if len(reglas_db) != len(ids_enviados):
        raise HTTPException(400, "Algunos IDs enviados no existen")

    mapa_prioridad = {r.id: r.prioridad_regla for r in body.orden}
    for regla in reglas_db:
        regla.prioridad_regla = mapa_prioridad[regla.id]

    db.commit()
    return {"mensaje": "Orden actualizado", "reglas_actualizadas": len(reglas_db)}


@router.post("")
def crear_regla(
    body: CrearReglaRequest,
    db: Session = Depends(get_db),
    payload: dict = Depends(require_role(Role.ADMIN)),
):
    max_prioridad = (db.query(CategoryKeyword).count() + 1) * 10
    regla = CategoryKeyword(
        keyword=body.keyword.lower().strip(),
        category_l1=body.category_l1.strip(),
        prioridad_regla=max_prioridad,
        created_by=payload.id,
    )
    db.add(regla)
    db.commit()
    db.refresh(regla)  # tras commit el objeto queda expirado y se serializaría vacío
    return regla


@router.delete("/{regla_id}", status_code=204)
def eliminar_regla(regla_id: int, db: Session = Depends(get_db), _=Depends(require_role(Role.ADMIN))):
    regla = db.query(CategoryKeyword).filter_by(id=regla_id).first()
    if not regla:
        raise HTTPException(404, "Regla no encontrada")
    db.delete(regla)
    db.commit()
