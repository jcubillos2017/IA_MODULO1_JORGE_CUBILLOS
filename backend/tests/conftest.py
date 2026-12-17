import os
import sys
import tempfile
from pathlib import Path

import pytest

# BD temporal aislada para las pruebas (no toca la del servidor de desarrollo).
os.environ["TEMP_DB_PATH"] = str(Path(tempfile.gettempdir()) / "infosoporte_test.db")
os.environ.setdefault("ANTHROPIC_API_KEY", "")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402
from main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    # Sin inicio de sesión: no se envían credenciales en ninguna solicitud.
    with TestClient(app) as c:  # dispara startup -> recrea BD + semilla
        yield c
