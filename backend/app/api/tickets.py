from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.dependencies import require_role, get_current_user_id
from app.models.enums import Role
from app.models.ticket import Ticket
from app.models.category_keyword import CategoryKeyword
from app.models.data_processing_log import DataProcessingLog
from app.schemas.ticket import (
    TicketAdminOut, TicketGerenciaOut, CorregirCategoriaRequest, CorregirCierreRequest,
    CargaOut, EliminarCargaRequest,
)
from app.services.excel_ingestion import procesar_excel_soporte
from app.db.session import get_db

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.get("")
def listar_tickets(
    solicitante: str | None = Query(None),
    prioridad: str | None = Query(None),
    category_l1: str | None = Query(None),
    mes: int | None = Query(None, ge=1, le=12),
    anio: int | None = Query(None),
    sin_cierre: bool | None = Query(None, description="Filtrar solo tickets sin Hora de cierre"),
    db: Session = Depends(get_db),
    user=Depends(require_role(Role.ADMIN, Role.GERENCIA)),
    propietario: str | None = Query(None),
):
    query = db.query(Ticket)

    if solicitante:
        query = query.filter(Ticket.solicitante.ilike(f"%{solicitante}%"))
    if prioridad:
        query = query.filter(Ticket.prioridad == prioridad)
    if category_l1:
        query = query.filter(Ticket.category_l1 == category_l1)
    if anio:
        query = query.filter(func.extract("year", Ticket.creation_time) == anio)
    if mes:
        query = query.filter(func.extract("month", Ticket.creation_time) == mes)
    if sin_cierre:
        query = query.filter(Ticket.closing_time.is_(None))
    if propietario:
        query = query.filter(Ticket.propietario == propietario)
    if propietario:
        query = query.filter(Ticket.propietario.ilike(f"%{propietario}%"))    

    tickets = query.order_by(Ticket.creation_time.desc()).limit(500).all()

    # Gerencia ve agregados sin PII; Admin ve el detalle completo
    schema = TicketAdminOut if user.role == Role.ADMIN else TicketGerenciaOut
    return [schema.model_validate(t) for t in tickets]


@router.post("/upload-excel")
async def subir_excel_manual(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
    _=Depends(require_role(Role.ADMIN)),
):
    if not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(400, "Solo se aceptan archivos .xlsx")

    contenido = await file.read()
    if len(contenido) > 20 * 1024 * 1024:
        raise HTTPException(413, "Archivo excede el tamaño máximo permitido (20MB)")

    tickets_count = procesar_excel_soporte(
        contenido, db, source=f"manual:{user_id}:{file.filename}"
    )

    db.add(DataProcessingLog(user_id=user_id, action="upload_excel", resource=file.filename))
    db.commit()

    return {"mensaje": "Procesado correctamente", "tickets_insertados": tickets_count}


@router.patch("/{ticket_id}/categoria")
def corregir_categoria(
    ticket_id: int,
    body: CorregirCategoriaRequest,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
    _=Depends(require_role(Role.ADMIN)),
):
    ticket = db.query(Ticket).filter_by(id=ticket_id).first()
    if not ticket:
        raise HTTPException(404, "Ticket no encontrado")

    categoria_anterior = ticket.category_l1
    ticket.category_l1 = body.nueva_categoria.strip()
    ticket.category_inferida = False
    ticket.category_corregida_manualmente = True

    if body.agregar_regla and body.keyword_sugerida:
        existe = db.query(CategoryKeyword).filter_by(
            keyword=body.keyword_sugerida.lower().strip()
        ).first()
        if not existe:
            max_prioridad = (db.query(CategoryKeyword).count() + 1) * 10
            db.add(CategoryKeyword(
                keyword=body.keyword_sugerida.lower().strip(),
                category_l1=body.nueva_categoria.strip(),
                prioridad_regla=max_prioridad,
                created_by=user_id,
            ))

    db.add(DataProcessingLog(
        user_id=user_id,
        action="correccion_categoria",
        resource=f"ticket:{ticket_id}:{categoria_anterior}->{body.nueva_categoria}",
    ))

    db.commit()
    return {"mensaje": "Categoría actualizada", "regla_agregada": body.agregar_regla}


@router.patch("/{ticket_id}/cierre")
def corregir_hora_cierre(
    ticket_id: int,
    body: CorregirCierreRequest,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
    _=Depends(require_role(Role.ADMIN)),
):
    """
    Corrige manualmente un ticket que quedó sin 'Hora de cierre' (alerta
    mostrada en el dashboard). Necesario porque sin este dato el ticket no
    entra en el cálculo de Horas Transcurridas / Promedio Horas Soporte.
    """
    ticket = db.query(Ticket).filter_by(id=ticket_id).first()
    if not ticket:
        raise HTTPException(404, "Ticket no encontrado")

    if body.closing_time < ticket.creation_time:
        raise HTTPException(400, "La hora de cierre no puede ser anterior a la hora de creación")

    ticket.closing_time = body.closing_time

    db.add(DataProcessingLog(
        user_id=user_id,
        action="correccion_hora_cierre",
        resource=f"ticket:{ticket_id}",
    ))

    db.commit()
    return {"mensaje": "Hora de cierre actualizada"}


@router.get("/cargas", response_model=list[CargaOut])
def listar_cargas(
    db: Session = Depends(get_db),
    _=Depends(require_role(Role.ADMIN)),
):
    """
    Agrupa los tickets por su origen de carga (source_email_id): cada fila
    representa un envío de Excel manual o una ingesta automática por correo.
    Permite identificar y luego eliminar una carga completa (ej. un archivo
    subido por error, o la carga del mes anterior que se reemplazará).
    """
    filas = (
        db.query(
            Ticket.source_email_id,
            func.count(Ticket.id).label("total"),
            func.min(Ticket.created_at).label("fecha_min"),
            func.max(Ticket.created_at).label("fecha_max"),
        )
        .group_by(Ticket.source_email_id)
        .order_by(func.max(Ticket.created_at).desc())
        .all()
    )

    return [
        CargaOut(
            source_email_id=fila.source_email_id or "(sin origen registrado)",
            total_tickets=fila.total,
            fecha_min=fila.fecha_min,
            fecha_max=fila.fecha_max,
        )
        for fila in filas
    ]


@router.post("/cargas/eliminar")
def eliminar_carga(
    body: EliminarCargaRequest,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
    _=Depends(require_role(Role.ADMIN)),
):
    """
    Elimina TODOS los tickets de una carga (mismo source_email_id).
    Acción irreversible desde la aplicación - no hay papelera ni soft-delete.
    Queda registrada en data_processing_log para auditoría.
    """
    cantidad = (
        db.query(Ticket)
        .filter(Ticket.source_email_id == body.source_email_id)
        .delete(synchronize_session=False)
    )

    if cantidad == 0:
        raise HTTPException(404, "No se encontraron tickets para ese origen de carga")

    db.add(DataProcessingLog(
        user_id=user_id,
        action="eliminar_carga",
        resource=f"source_email_id:{body.source_email_id}:tickets_eliminados:{cantidad}",
    ))

    db.commit()
    return {"mensaje": f"Carga eliminada: {cantidad} tickets", "tickets_eliminados": cantidad}
