import unicodedata
from sqlalchemy.orm import Session

from app.models.category_keyword import CategoryKeyword

CATEGORIA_SIN_ASIGNAR = "00 - Sin Categorizar"

VALORES_PLACEHOLDER_KACE = (
    "selecciones la categoria",
    "seleccione la categoria",
    "",
    "nan",
)


def _normalizar(texto: str) -> str:
    texto = str(texto).strip().lower()
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()


def clasificar_categoria(categoria_raw: str, incident_txt: str, db: Session) -> tuple[str, bool]:
    """
    Devuelve (categoria_final, fue_inferida).
    Si el agente ya asignó una categoría real en KACE, se respeta tal cual.
    Solo se infiere cuando KACE trae el placeholder sin seleccionar.
    Las reglas viven en BD (tabla category_keywords), editables desde la UI
    de administración - no hardcodeadas en este archivo.
    """
    valor = str(categoria_raw).strip()
    if _normalizar(valor) not in VALORES_PLACEHOLDER_KACE:
        return valor, False

    texto_normalizado = _normalizar(incident_txt)
    reglas = db.query(CategoryKeyword).order_by(CategoryKeyword.prioridad_regla).all()

    for regla in reglas:
        if _normalizar(regla.keyword) in texto_normalizado:
            return regla.category_l1, True

    return CATEGORIA_SIN_ASIGNAR, True
