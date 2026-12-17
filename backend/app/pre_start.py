"""
Healthcheck previo al arranque: verifica que la base de datos temporal
SQLite sea accesible
y (opcionalmente) egress hacia api.anthropic.com, para fallar rápido
y con un mensaje claro en vez de un timeout confuso en producción.
"""


import sys
from urllib.request import urlopen
from pathlib import Path
# Agrega la carpeta raíz (backend) a sys.path
sys.path.append(str(Path(__file__).resolve().parents[1]))

# Importaciones propias de tu proyecto (ahora ya no darán error)


from app.db.session import engine


def check_db():
    try:
        with engine.connect() as conn:
            conn.exec_driver_sql("SELECT 1")
        print("[pre_start] Base de datos temporal SQLite OK")
    except Exception as e:
        print(f"[pre_start] ERROR: no se pudo abrir la base de datos temporal SQLite: {e}")
        sys.exit(1)


def check_ai_egress():
    try:
        with urlopen("https://api.anthropic.com", timeout=5.0) as resp:
            if resp.status >= 500:
                raise RuntimeError(f"status {resp.status}")
        print("[pre_start] Egress hacia api.anthropic.com OK")
    except Exception as e:
        print(f"[pre_start] ADVERTENCIA: sin egress hacia api.anthropic.com: {e}")
        print("[pre_start] Verificar reglas de firewall/proxy corporativo.")


if __name__ == "__main__":
    check_db()
    check_ai_egress()
