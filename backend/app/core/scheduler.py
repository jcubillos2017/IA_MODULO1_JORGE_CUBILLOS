import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.services.email_ingestion import revisar_buzon
from app.services.kerberos_auth import obtener_ticket_kerberos

logger = logging.getLogger("email_ingestion")

scheduler = BackgroundScheduler()


def iniciar_scheduler():
    scheduler.add_job(
        _job_revisar_buzon,
        trigger="cron",
        day="1-5",
        hour="*/2",
        id="revisar_buzon_soporte",
        replace_existing=True,
    )
    scheduler.start()


def _job_revisar_buzon():
    try:
        obtener_ticket_kerberos()
    except RuntimeError as e:
        logger.error(f"No se pudo obtener ticket Kerberos: {e}")
        return

    resultado = revisar_buzon()
    if resultado["errores"]:
        logger.warning(f"Ingesta con errores: {resultado['errores']}")
    logger.info(
        f"Ingesta completada: {resultado['procesados']} procesados, "
        f"{resultado['omitidos']} omitidos"
    )
