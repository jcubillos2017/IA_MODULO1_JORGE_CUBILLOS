import hashlib

from exchangelib import Credentials, Account, Configuration, DELEGATE, Q
from exchangelib.transport import KERBEROS
from exchangelib.errors import UnauthorizedError, TransportError

from app.core.config import settings
from app.db.session import SessionLocal
from app.models.processed_email import ProcessedEmail
from app.services.excel_ingestion import procesar_excel_soporte

REMITENTE_ESPERADO = "reporter@kace.prchile.cl"


def _conectar_exchange() -> Account:
    config = Configuration(
        server=settings.EWS_SERVER,   # host del CAS interno, ej. mail.presidencia.cl
        auth_type=KERBEROS,
        credentials=None,             # con Kerberos el ticket ya autentica, no se pasa user/pass
    )
    return Account(
        primary_smtp_address=settings.MAILBOX_ADDRESS,   # presentaciones@presidencia.cl
        config=config,
        access_type=DELEGATE,         # requiere permiso Full Access delegado al service account
        autodiscover=False,
    )


def _validar_remitente(item) -> bool:
    """
    exchangelib resuelve item.sender.email_address desde el store de Exchange,
    no desde un header de texto plano falsificable por un cliente SMTP externo.
    """
    if not item.sender or not item.sender.email_address:
        return False
    return item.sender.email_address.lower() == REMITENTE_ESPERADO.lower()


def revisar_buzon() -> dict:
    resultado = {"procesados": 0, "omitidos": 0, "errores": []}

    try:
        account = _conectar_exchange()
    except UnauthorizedError:
        resultado["errores"].append("Credenciales/ticket Kerberos inválido o cuenta bloqueada")
        return resultado
    except TransportError as e:
        resultado["errores"].append(f"No se pudo conectar al servidor EWS: {e}")
        return resultado

    db = SessionLocal()
    try:
        mensajes = account.inbox.filter(
            Q(sender__contains=REMITENTE_ESPERADO) & Q(is_read=False)
        ).order_by("-datetime_received")

        for item in mensajes:
            message_id = item.message_id or f"internal:{item.id}"

            if db.query(ProcessedEmail).filter_by(message_id=message_id).first():
                resultado["omitidos"] += 1
                continue

            remitente_ok = _validar_remitente(item)

            for attachment in item.attachments:
                if not attachment.name.lower().endswith(".xlsx"):
                    continue

                contenido = attachment.content
                if len(contenido) > 20 * 1024 * 1024:
                    resultado["errores"].append(f"{attachment.name}: excede tamaño máximo")
                    continue

                file_hash = hashlib.sha256(contenido).hexdigest()

                if not remitente_ok:
                    resultado["errores"].append(
                        f"{attachment.name}: remitente no coincide con {REMITENTE_ESPERADO}, requiere revisión manual"
                    )
                    continue

                try:
                    tickets_count = procesar_excel_soporte(contenido, db, source=f"exchange:{message_id}")
                    db.add(ProcessedEmail(
                        message_id=message_id,
                        attachment_hash=file_hash,
                        sender_verified=remitente_ok,
                        tickets_inserted=tickets_count,
                    ))
                    db.commit()
                    resultado["procesados"] += 1
                except Exception as e:
                    db.rollback()
                    resultado["errores"].append(f"{attachment.name}: {str(e)}")

            item.is_read = True
            item.save(update_fields=["is_read"])
    finally:
        db.close()

    return resultado
