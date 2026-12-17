import hashlib
import io
import re
import unicodedata

import pandas as pd
from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.models.propietario import Propietario
from app.services.category_classifier import clasificar_categoria

# Mapeo tolerante: se han observado al menos 2 formatos reales de origen
# (headers técnicos snake_case y headers en español desde otro export de KACE).
# Estas columnas son OBLIGATORIAS - si falta alguna, la ingesta se rechaza.
COLUMN_ALIASES = {
    "ticket_number": ["id del ticket", "ticket", "n ticket", "nro ticket"],
    "solicitante":   ["remitente", "solicitante"],
    "prioridad":     ["prioridad"],
    "categoria":     ["categoria", "category_name"],
    "incident_txt":  ["titulo su requerimiento", "titulo", "incident_txt", "descripcion"],
    "creation_time": ["creado", "creation_time", "fecha creacion"],
    "closing_time":  ["hora de cierre", "closing_time", "fecha cierre"],
}

# Propietario es OPCIONAL: puede no venir en Excels de meses anteriores.
# "propietario" va primero porque es el nombre canónico esperado; el resto
# quedan como alias por si algún mes KACE lo exporta con otro encabezado.
PROPIETARIO_ALIASES = ["propietario", "tecnico", "técnico", "resuelto por", "asignado a", "owner"]


def _normalizar(texto) -> str:
    texto = str(texto).strip().lower()
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    texto = re.sub(r"[^\w\s]", "", texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto


def _mapear_columnas(columnas_reales: list) -> dict:
    normalizadas = {_normalizar(c): c for c in columnas_reales if pd.notna(c)}
    mapeo = {}
    faltantes = []

    for campo_logico, alias_list in COLUMN_ALIASES.items():
        encontrado = None
        for alias in alias_list:
            if alias in normalizadas:
                encontrado = normalizadas[alias]
                break
        if encontrado:
            mapeo[campo_logico] = encontrado
        else:
            faltantes.append(campo_logico)

    if faltantes:
        raise ValueError(
            f"El Excel no tiene columnas reconocibles para: {faltantes}. "
            f"Columnas reales encontradas: {columnas_reales}"
        )
    return mapeo


def _detectar_columna_propietario(columnas_reales: list) -> str | None:
    normalizadas = {_normalizar(c): c for c in columnas_reales if pd.notna(c)}
    for alias in PROPIETARIO_ALIASES:
        if alias in normalizadas:
            return normalizadas[alias]
    return None


def _detectar_fila_header(df_crudo: pd.DataFrame) -> int:
    """
    El header puede estar en la fila 1 (export crudo de KACE) o más abajo
    si el archivo trae título/temporada arriba (ej. 'INFORME DE SOPORTE MENSUAL').
    Se detecta buscando la primera fila con >= 3 alias reconocidos.
    """
    for idx in range(min(10, len(df_crudo))):
        candidatos = [_normalizar(c) for c in df_crudo.iloc[idx].tolist() if pd.notna(c)]
        coincidencias = sum(
            1 for alias_list in COLUMN_ALIASES.values()
            for alias in alias_list if alias in candidatos
        )
        if coincidencias >= 3:
            return idx
    raise ValueError("No se pudo detectar la fila de encabezados en el Excel")


def _parsear_fecha_robusto(serie: pd.Series, campo: str) -> pd.Series:
    formatos = ["%d/%m/%Y %H:%M:%S", "%d-%m-%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S"]
    resultado = pd.Series([pd.NaT] * len(serie), index=serie.index)

    for fmt in formatos:
        pendientes = resultado.isna()
        if not pendientes.any():
            break
        resultado[pendientes] = pd.to_datetime(serie[pendientes], format=fmt, errors="coerce")

    no_parseadas = resultado.isna().sum()
    if no_parseadas > 0:
        print(f"[excel_ingestion] ALERTA: {no_parseadas} valores de '{campo}' "
              f"no coincidieron con ningún formato de fecha conocido")

    return resultado


def _get_or_create_propietario(db: Session, nombre: str) -> None:
    existente = db.query(Propietario).filter_by(nombre=nombre).first()
    if not existente:
        db.add(Propietario(nombre=nombre))
        db.flush()


def procesar_excel_soporte(contenido_bytes: bytes, db: Session, source: str) -> int:
    df_crudo = pd.read_excel(io.BytesIO(contenido_bytes), engine="openpyxl", header=None)

    fila_header = _detectar_fila_header(df_crudo)
    df = df_crudo.copy()
    df.columns = df.iloc[fila_header]
    df = df.iloc[fila_header + 1:].reset_index(drop=True)

    mapeo = _mapear_columnas(list(df.columns))
    df = df.rename(columns={v: k for k, v in mapeo.items()})
    df = df.dropna(subset=["ticket_number"])

    columna_propietario = _detectar_columna_propietario(list(df_crudo.iloc[fila_header].tolist()))
    if columna_propietario:
        df = df.rename(columns={columna_propietario: "propietario"})

    df["creation_time"] = _parsear_fecha_robusto(df["creation_time"], "CREATION_TIME")
    df["closing_time"] = _parsear_fecha_robusto(df["closing_time"], "CLOSING_TIME")
    df = df[df["creation_time"].notna()]

    insertados = 0
    for _, row in df.iterrows():
        ticket_number = int(row["ticket_number"])

        existe = db.query(Ticket).filter_by(ticket_number=ticket_number).first()
        if existe:
            continue

        categoria_final, fue_inferida = clasificar_categoria(
            row["categoria"], row["incident_txt"], db
        )
        categoria_partes = categoria_final.split("::")

        solicitante = str(row["solicitante"]).strip()

        propietario_valor = None
        if "propietario" in df.columns and pd.notna(row.get("propietario")):
            propietario_candidato = str(row["propietario"]).strip()
            if propietario_candidato:
                propietario_valor = propietario_candidato
                _get_or_create_propietario(db, propietario_valor)

        ticket = Ticket(
            ticket_number=ticket_number,
            solicitante=solicitante,
            solicitante_hash=hashlib.sha256(solicitante.encode("utf-8")).hexdigest(),
            propietario=propietario_valor,
            prioridad=str(row["prioridad"]).strip(),
            category_l1=categoria_partes[0].strip() if len(categoria_partes) > 0 else None,
            category_l2=categoria_partes[1].strip() if len(categoria_partes) > 1 else None,
            category_l3=categoria_partes[2].strip() if len(categoria_partes) > 2 else None,
            category_inferida=fue_inferida,
            incident_txt=str(row["incident_txt"]).strip(),
            creation_time=row["creation_time"],
            closing_time=row["closing_time"] if pd.notna(row["closing_time"]) else None,
            source_email_id=source,
        )
        db.add(ticket)
        insertados += 1

    db.commit()
    return insertados