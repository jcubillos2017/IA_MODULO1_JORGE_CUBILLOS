import subprocess

from app.core.config import settings


def obtener_ticket_kerberos():
    """
    kinit con keytab: no requiere password interactiva. El ticket dura
    ~10h típicamente (según policy del realm de AD), por eso se renueva
    antes de cada job del scheduler, no una sola vez al boot.
    """
    if not settings.KEYTAB_PATH or not settings.KERBEROS_PRINCIPAL:
        raise RuntimeError("KEYTAB_PATH / KERBEROS_PRINCIPAL no configurados en .env")

    result = subprocess.run(
        ["kinit", "-kt", settings.KEYTAB_PATH, settings.KERBEROS_PRINCIPAL],
        capture_output=True, text=True, timeout=10,
    )
    if result.returncode != 0:
        raise RuntimeError(f"kinit falló: {result.stderr}")
