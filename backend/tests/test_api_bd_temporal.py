"""Pruebas de humo contra la base de datos temporal SQLite."""
import io

from openpyxl import Workbook

from app.db.session import engine


def _excel_demo() -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.append(["ID del ticket", "Remitente", "Prioridad", "Categoria",
               "Titulo", "Creado", "Hora de cierre", "Propietario"])
    ws.append([1001, "Juan Perez", "High", "Hardware::Impresora", "No imprime",
               "05/03/2026 09:00:00", "05/03/2026 11:30:00", "Tecnico A"])
    ws.append([1002, "Maria Soto", "Medium", "Seleccione la categoria", "Problema con correo outlook",
               "10/03/2026 10:00:00", None, "Tecnico B"])
    ws.append([1003, "Pedro Diaz", "Low", "Software::Office", "Excel se cierra",
               "02/04/2025 08:00:00", "02/04/2025 09:00:00", "Tecnico A"])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def test_motor_es_sqlite():
    assert engine.dialect.name == "sqlite"


def test_health(client):
    assert client.get("/api/health").json()["status"] == "ok"


def test_semilla_usuarios(client):
    r = client.get("/api/users")
    assert r.status_code == 200
    roles = sorted(u["role"] for u in r.json())
    assert roles == ["admin", "gerencia"]
    assert all("password" not in k for u in r.json() for k in u)


def test_auditoria_se_atribuye_al_admin(client):
    from app.db.session import SessionLocal
    from app.models import User
    client.post("/api/category-keywords", json={"keyword": "tmp", "category_l1": "Tmp"})
    reglas = client.get("/api/category-keywords").json()
    admin_id = reglas[-1]["created_by"]
    db = SessionLocal()
    try:
        assert db.get(User, admin_id).role.value == "admin"
    finally:
        db.close()
    client.delete(f"/api/category-keywords/{reglas[-1]['id']}")


def test_sin_login(client):
    # los endpoints de autenticación ya no existen
    assert client.post("/api/auth/login", json={"email": "a@b.cl", "password": "x"}).status_code == 404
    # y los protegidos responden sin token (como el Admin por defecto)
    assert client.get("/api/users").status_code == 200
    assert client.get("/api/users/1/password").status_code in (404, 405)


def test_crud_reglas_categoria(client):
    r = client.post("/api/category-keywords",
                    json={"keyword": "Outlook", "category_l1": "Correo"})
    assert r.status_code == 200, r.text
    regla_id = r.json()["id"]
    r = client.post("/api/category-keywords",
                    json={"keyword": "vpn", "category_l1": "Redes"})
    otra_id = r.json()["id"]

    reglas = client.get("/api/category-keywords").json()
    assert [x["keyword"] for x in reglas] == ["outlook", "vpn"]
    assert reglas[0]["created_at"] is not None  # server_default func.now()

    r = client.put("/api/category-keywords/reordenar", json={
        "orden": [{"id": regla_id, "prioridad_regla": 50}, {"id": otra_id, "prioridad_regla": 5}]})
    assert r.status_code == 200
    reglas = client.get("/api/category-keywords").json()
    assert [x["keyword"] for x in reglas] == ["vpn", "outlook"]

    assert client.delete(f"/api/category-keywords/{otra_id}").status_code == 204
    assert len(client.get("/api/category-keywords").json()) == 1


def test_tickets_carga_filtros_y_correcciones(client):
    r = client.post("/api/tickets/upload-excel",
                    files={"file": ("demo.xlsx", _excel_demo(),
                                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")})
    assert r.status_code == 200, r.text
    assert r.json()["tickets_insertados"] == 3
    # la auditoría queda a nombre del Admin por defecto
    from app.db.session import SessionLocal
    from app.models import DataProcessingLog
    db = SessionLocal()
    try:
        log = db.query(DataProcessingLog).filter_by(action="upload_excel").one()
        assert log.user_id == client.get("/api/users").json()[0]["id"]
    finally:
        db.close()

    todos = client.get("/api/tickets").json()
    assert len(todos) == 3
    # categoría inferida por la regla "outlook" creada en la prueba anterior
    t1002 = next(t for t in todos if t["ticket_number"] == 1002)
    assert t1002["category_l1"] == "Correo" and t1002["category_inferida"] is True

    # filtros año/mes (extract) e ilike (insensible a mayúsculas)
    assert len(client.get("/api/tickets?anio=2026").json()) == 2
    assert len(client.get("/api/tickets?anio=2026&mes=3").json()) == 2
    assert len(client.get("/api/tickets?anio=2025&mes=4").json()) == 1
    assert len(client.get("/api/tickets?solicitante=PEREZ").json()) == 1
    assert len(client.get("/api/tickets?sin_cierre=true").json()) == 1


    r = client.patch(f"/api/tickets/{t1002['id']}/cierre",
                     json={"closing_time": "2026-03-10T15:00:00"})
    assert r.status_code == 200
    r = client.patch(f"/api/tickets/{t1002['id']}/categoria",
                     json={"nueva_categoria": "Correo Electronico"})
    assert r.status_code == 200
    assert client.get("/api/tickets?sin_cierre=true").json() == []

    kpi = client.get("/api/dashboard/resumen-kpi?anio=2026&mes_desde=1&mes_hasta=6")
    assert kpi.status_code == 200, kpi.text
    mensual = client.get("/api/dashboard/informe-mensual?anio=2026&mes=3").json()
    assert mensual["total"] == 2 and mensual["total_alta"] == 1
    assert mensual["total_horas_transcurridas"] == 7.5
    prop = client.get("/api/dashboard/carga-por-propietario?anio=2026")
    assert prop.status_code == 200, prop.text

    cargas = client.get("/api/tickets/cargas").json()
    assert cargas[0]["total_tickets"] == 3
    r = client.post("/api/tickets/cargas/eliminar",
                    json={"source_email_id": cargas[0]["source_email_id"]})
    assert r.json()["tickets_eliminados"] == 3
    assert client.get("/api/tickets").json() == []


def test_bd_se_reinicia_en_cada_arranque(client):
    from main import app
    from fastapi.testclient import TestClient
    client.post("/api/category-keywords", json={"keyword": "x", "category_l1": "Y"})
    with TestClient(app) as nuevo:  # simula un reinicio del backend
        assert nuevo.get("/api/category-keywords").json() == []
