from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api import tickets, category_keywords, users, dashboard
from app.db.bootstrap import inicializar_bd

app = FastAPI(title="Analisis de Soporte")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(tickets.router, prefix="/api")
app.include_router(category_keywords.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")


@app.get("/api/health")
def health():
    return {"status": "ok", "email_ingestion": settings.ENABLE_EMAIL_INGESTION}


@app.on_event("startup")
def startup():
    # BD temporal: se recrea vacía (con usuarios semilla) en cada arranque.
    inicializar_bd()

    if settings.ENABLE_EMAIL_INGESTION:
        from app.core.scheduler import iniciar_scheduler
        iniciar_scheduler()
    else:
        print("[startup] Ingesta automática de correo DESACTIVADA (ENABLE_EMAIL_INGESTION=false)")
