from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.dependencies import require_role, get_current_user_id
from app.models.enums import Role
from app.models.ticket import Ticket
from app.services.ai_insights import generar_conclusiones
from app.services.category_classifier import CATEGORIA_SIN_ASIGNAR
from app.db.session import get_db

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


def _agregados_periodo(db: Session, anio: int, mes: int | None = None):
    query = db.query(Ticket).filter(func.extract("year", Ticket.creation_time) == anio)
    if mes:
        query = query.filter(func.extract("month", Ticket.creation_time) == mes)

    tickets = query.all()
    total = len(tickets)
    total_alta = sum(1 for t in tickets if t.prioridad.lower() == "high")
    total_media = sum(1 for t in tickets if t.prioridad.lower() == "medium")
    inferidas = sum(1 for t in tickets if t.category_inferida)
    tickets_sin_cierre = sum(1 for t in tickets if t.closing_time is None)

    # "Horas Transcurridas": SUMA de (hora cierre - hora creación) de todos
    # los tickets YA CERRADOS del período. Un ticket sin 'closing_time' no
    # tiene ese dato todavía, así que no entra en la suma.
    tickets_cerrados = [t for t in tickets if t.closing_time is not None]
    total_horas_transcurridas = sum(
        (t.closing_time - t.creation_time).total_seconds() for t in tickets_cerrados
    ) / 3600

    # "Horas Soporte": promedio = suma total de horas transcurridas / total
    # de tickets del período (no solo los cerrados, tal como se definió).
    promedio_horas_soporte = (total_horas_transcurridas / total) if total else 0

    categorias = {}
    for t in tickets:
        if t.category_l1 and t.category_l1 != CATEGORIA_SIN_ASIGNAR:
            categorias[t.category_l1] = categorias.get(t.category_l1, 0) + 1
    top_categorias = sorted(categorias.items(), key=lambda x: x[1], reverse=True)[:5]

    return {
        "total": total,
        "total_alta": total_alta,
        "total_media": total_media,
        "pct_alta": round((total_alta / total * 100), 1) if total else 0,
        "pct_media": round((total_media / total * 100), 1) if total else 0,
        "total_horas_transcurridas": round(total_horas_transcurridas, 1),
        "promedio_horas_soporte": round(promedio_horas_soporte, 1),
        "tiempo_promedio_horas": round(promedio_horas_soporte, 1),  # alias, usado por /comparativo
        "top_categorias": top_categorias,
        "pct_categorias_inferidas": round((inferidas / total * 100), 1) if total else 0,
        "tickets_sin_cierre": tickets_sin_cierre,
    }


@router.get("/informe-mensual")
def informe_mensual(
    anio: int = Query(...),
    mes: int = Query(..., ge=1, le=12),
    db: Session = Depends(get_db),
    _=Depends(require_role(Role.ADMIN, Role.GERENCIA)),
):
    return _agregados_periodo(db, anio, mes)


@router.get("/informe-anual")
def informe_anual(
    anio: int = Query(...),
    db: Session = Depends(get_db),
    _=Depends(require_role(Role.ADMIN, Role.GERENCIA)),
):
    return _agregados_periodo(db, anio)


@router.get("/comparativo")
def comparativo(
    anio_actual: int = Query(...),
    anio_anterior: int = Query(...),
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
    _=Depends(require_role(Role.ADMIN, Role.GERENCIA)),
):
    actual = _agregados_periodo(db, anio_actual)
    anterior = _agregados_periodo(db, anio_anterior)

    variacion_pct = (
        round(((actual["total"] - anterior["total"]) / anterior["total"] * 100), 1)
        if anterior["total"] else 0
    )

    agregados = {
        "total_actual": actual["total"],
        "total_anterior": anterior["total"],
        "variacion_pct": variacion_pct,
        "pct_alta_actual": actual["pct_alta"],
        "pct_alta_anterior": anterior["pct_alta"],
        "tiempo_promedio_actual": actual["tiempo_promedio_horas"],
        "tiempo_promedio_anterior": anterior["tiempo_promedio_horas"],
        "top_categorias": actual["top_categorias"],
        "pct_categorias_inferidas": actual["pct_categorias_inferidas"],
    }

    try:
        conclusiones = generar_conclusiones(agregados, db=db, user_id=user_id)
    except Exception as e:
        conclusiones = f"No se pudieron generar las conclusiones automáticas en este momento ({type(e).__name__})."

    return {"agregados": agregados, "conclusiones_ia": conclusiones}

@router.get("/carga-por-propietario")
def carga_por_propietario(
    anio: int = Query(...),
    mes_desde: int | None = Query(None, ge=1, le=12, description="Filtra desde este mes en adelante dentro del año"),
    db: Session = Depends(get_db),
    _=Depends(require_role(Role.ADMIN, Role.GERENCIA)),
    ):
    """
    Cantidad de tickets cerrados por propietario, para comparar carga de
    trabajo entre técnicos. Filtrable por año y mes-desde porque el proceso
    de KACE cambió en 2026 (antes todo se cerraba bajo una cuenta genérica
    'Supervisor_TI'; desde entonces cada técnico cierra con su propio perfil).
    """
    query = db.query(Ticket).filter(func.extract("year", Ticket.creation_time) == anio)
    if mes_desde:
        query = query.filter(func.extract("month", Ticket.creation_time) >= mes_desde)

    tickets = query.filter(Ticket.propietario.isnot(None)).all()

    conteo: dict[str, int] = {}
    conteo_alta: dict[str, int] = {}
    for t in tickets:
        conteo[t.propietario] = conteo.get(t.propietario, 0) + 1
        if t.prioridad.lower() == "high":
            conteo_alta[t.propietario] = conteo_alta.get(t.propietario, 0) + 1

    resultado = sorted(
        [
            {
                "propietario": nombre,
                "total_tickets": total,
                "tickets_prioridad_alta": conteo_alta.get(nombre, 0),
            }
            for nombre, total in conteo.items()
        ],
        key=lambda x: x["total_tickets"],
        reverse=True,
    )
    return resultado

@router.get("/comparativo-mensual")
def comparativo_mensual(
    anio_actual: int = Query(...),
    anio_anterior: int = Query(...),
    mes_hasta: int = Query(12, ge=1, le=12, description="Comparar desde enero hasta este mes"),
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
    _=Depends(require_role(Role.ADMIN, Role.GERENCIA)),
):
    meses = list(range(1, mes_hasta + 1))
    serie_actual = [_agregados_periodo(db, anio_actual, m) for m in meses]
    serie_anterior = [_agregados_periodo(db, anio_anterior, m) for m in meses]

    total_actual = sum(s["total"] for s in serie_actual)
    total_anterior = sum(s["total"] for s in serie_anterior)
    alta_actual = sum(s["total_alta"] for s in serie_actual)
    alta_anterior = sum(s["total_alta"] for s in serie_anterior)

    categorias_actual: dict[str, int] = {}
    for s in serie_actual:
        for cat, cnt in s["top_categorias"]:
            categorias_actual[cat] = categorias_actual.get(cat, 0) + cnt

    categorias_anterior: dict[str, int] = {}
    for s in serie_anterior:
        for cat, cnt in s["top_categorias"]:
            categorias_anterior[cat] = categorias_anterior.get(cat, 0) + cnt

    variacion_pct = round(((total_actual - total_anterior) / total_anterior * 100), 1) if total_anterior else 0
    pct_alta_actual = round((alta_actual / total_actual * 100), 1) if total_actual else 0
    pct_alta_anterior = round((alta_anterior / total_anterior * 100), 1) if total_anterior else 0

    tiempo_prom_actual = (
        round(sum(s["promedio_horas_soporte"] * s["total"] for s in serie_actual) / total_actual, 1)
        if total_actual else 0
    )
    tiempo_prom_anterior = (
        round(sum(s["promedio_horas_soporte"] * s["total"] for s in serie_anterior) / total_anterior, 1)
        if total_anterior else 0
    )

    resumen = {
        "total_actual": total_actual,
        "total_anterior": total_anterior,
        "variacion_pct": variacion_pct,
        "pct_alta_actual": pct_alta_actual,
        "pct_alta_anterior": pct_alta_anterior,
        "tiempo_promedio_actual": tiempo_prom_actual,
        "tiempo_promedio_anterior": tiempo_prom_anterior,
        "top_categorias": sorted(categorias_actual.items(), key=lambda x: x[1], reverse=True)[:5],
        "pct_categorias_inferidas": 0,
    }

    try:
        conclusiones = generar_conclusiones(resumen, db=db, user_id=user_id)
    except Exception as e:
        conclusiones = f"No se pudieron generar las conclusiones automáticas en este momento ({type(e).__name__})."

    return {
        "meses": meses,
        "serie_actual": [
            {"mes": m, "total": s["total"], "total_alta": s["total_alta"], "total_media": s["total_media"]}
            for m, s in zip(meses, serie_actual)
        ],
        "serie_anterior": [
            {"mes": m, "total": s["total"], "total_alta": s["total_alta"], "total_media": s["total_media"]}
            for m, s in zip(meses, serie_anterior)
        ],
        "resumen": resumen,
        "categorias_actual": sorted(categorias_actual.items(), key=lambda x: x[1], reverse=True),
        "categorias_anterior": sorted(categorias_anterior.items(), key=lambda x: x[1], reverse=True),
        "conclusiones_ia": conclusiones,
    }

@router.get("/resumen-kpi")
def resumen_kpi(
    anio: int = Query(...),
    mes_desde: int = Query(1, ge=1, le=12),
    mes_hasta: int = Query(12, ge=1, le=12),
    db: Session = Depends(get_db),
    _=Depends(require_role(Role.ADMIN, Role.GERENCIA)),
):
    query = db.query(Ticket).filter(
        func.extract("year", Ticket.creation_time) == anio,
        func.extract("month", Ticket.creation_time) >= mes_desde,
        func.extract("month", Ticket.creation_time) <= mes_hasta,
    )
    tickets = query.all()

    total = len(tickets)
    total_alta = sum(1 for t in tickets if t.prioridad.lower() == "high")
    total_media = sum(1 for t in tickets if t.prioridad.lower() == "medium")
    tickets_sin_cierre = sum(1 for t in tickets if t.closing_time is None)

    tickets_cerrados = [t for t in tickets if t.closing_time is not None]
    total_horas_transcurridas = sum(
        (t.closing_time - t.creation_time).total_seconds() for t in tickets_cerrados
    ) / 3600
    promedio_horas_soporte = (total_horas_transcurridas / total) if total else 0

    # Serie mensual para los gráficos de tendencia
    serie_mensual = []
    for m in range(mes_desde, mes_hasta + 1):
        tickets_mes = [t for t in tickets if t.creation_time.month == m]
        cerrados_mes = [t for t in tickets_mes if t.closing_time is not None]
        horas_mes = sum((t.closing_time - t.creation_time).total_seconds() for t in cerrados_mes) / 3600
        promedio_mes = round(horas_mes / len(tickets_mes), 1) if tickets_mes else 0
        serie_mensual.append({"mes": m, "total": len(tickets_mes), "promedio_horas": promedio_mes})

    # Tickets cerrados por propietario (conteo, top 8) - para el panel grande
    conteo_propietario: dict[str, int] = {}
    for t in tickets:
        if t.propietario:
            conteo_propietario[t.propietario] = conteo_propietario.get(t.propietario, 0) + 1

    por_propietario = sorted(
        [{"propietario": nombre, "total_tickets": cnt} for nombre, cnt in conteo_propietario.items()],
        key=lambda x: x["total_tickets"],
        reverse=True,
    )[:8]

    return {
        "total": total,
        "total_media": total_media,
        "total_alta": total_alta,
        "total_horas_transcurridas": round(total_horas_transcurridas, 1),
        "promedio_horas_soporte": round(promedio_horas_soporte, 1),
        "tickets_sin_cierre": tickets_sin_cierre,
        "serie_mensual": serie_mensual,
        "por_propietario": por_propietario,
    }