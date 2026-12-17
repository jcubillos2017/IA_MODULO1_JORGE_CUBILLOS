import anthropic

from app.core.config import settings
from app.models.data_processing_log import DataProcessingLog

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def generar_conclusiones(agregados: dict, db=None, user_id: int | None = None) -> str:
    """
    IMPORTANTE: 'agregados' NO debe contener nunca 'solicitante', 'incident_txt'
    libre, ni ningún campo identificable. Solo counts, promedios y porcentajes
    ya calculados en SQL/pandas. Esto es lo que evita que este módulo constituya
    una transferencia de datos personales a un tercero (Anthropic) bajo la
    Ley 21.719 - solo se transfieren estadísticas agregadas, no PII.
    """
    prompt = f"""
Analiza estos datos agregados de soporte TI (sin datos personales) y genera
conclusiones ejecutivas breves, en tono profesional para un informe de gerencia:

Volumen total: {agregados['total_actual']} vs {agregados['total_anterior']} (periodo anterior)
Variación de volumen: {agregados['variacion_pct']}%
Prioridad alta: {agregados['pct_alta_actual']}% del total (antes {agregados['pct_alta_anterior']}%)
Tiempo promedio de atención: {agregados['tiempo_promedio_actual']}h (antes {agregados['tiempo_promedio_anterior']}h)
Top categorías: {agregados['top_categorias']}
% de tickets con categoría inferida automáticamente (no seleccionada por el agente): {agregados.get('pct_categorias_inferidas', 0)}%

Genera: 1) resumen ejecutivo de 2-3 líneas, 2) 3-4 conclusiones puntuales, 3) implicancias operativas.
"""
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=800,
        messages=[{"role": "user", "content": prompt}],
    )

    if db is not None and user_id is not None:
        db.add(DataProcessingLog(
            user_id=user_id,
            action="ai_generation",
            resource="conclusiones_comparativo",
        ))
        db.commit()

    return response.content[0].text
