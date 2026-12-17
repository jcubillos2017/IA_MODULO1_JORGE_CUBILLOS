# Análisis de Soporte — Guía de arranque

## Sin inicio de sesión

La aplicación **no pide usuario ni contraseña**: al abrir el frontend se
entra directo al dashboard y se trabaja siempre como **Administrador**
(acceso a todas las pantallas). El backend no exige token: todas las
solicitudes, y sus registros de auditoría (`data_processing_log`), se
atribuyen al usuario Admin por defecto (`DEFAULT_ADMIN_EMAIL`). No hay
JWT, refresh tokens ni hashing de contraseñas. Pensado solo para uso
local o en red interna.

## Base de datos temporal (SQLite)

El backend usa una **base de datos temporal SQLite**: no necesita instalar
ni levantar ningún servidor de base de datos (ni Docker).

- Se guarda en un archivo de la carpeta temporal del sistema
  (`%TEMP%\infosoporte_temp.db` en Windows, `/tmp/infosoporte_temp.db` en
  Linux). Se puede cambiar con `TEMP_DB_PATH` en `.env`.
- **En cada arranque del backend la base se borra y se vuelve a crear**
  desde los modelos SQLAlchemy (`app/db/bootstrap.py`). **Todos los datos
  (tickets cargados, reglas, usuarios desactivados, auditoría) se pierden
  al reiniciar.** Después de cada reinicio hay que volver a subir el Excel.
  Ojo: con `uvicorn --reload` cada cambio de código también reinicia la BD.
- Usuarios semilla creados en cada arranque, sin contraseña (configurables
  en `.env`): Admin `admin@example.com` (`DEFAULT_ADMIN_EMAIL`) y Gerencia
  `gerencia@example.com` (`DEFAULT_GERENCIA_EMAIL`).

- `python init_db.py` recrea la base a mano (tablas + semilla) sin levantar
  el servidor; normalmente no hace falta.
- Pruebas automáticas (usan su propia BD temporal): `python -m pytest -q`
  (requiere `pip install pytest`).


## Backend

```bash
cd backend
python -m venv .venv

#habilitar el bloqueo de Windows
 Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Editar .env con: ANTHROPIC_API_KEY,
# y credenciales EWS/Kerberos si se activa la ingesta automática.
# La base de datos NO requiere configuración (ver sección "Base de datos temporal").

# (Opcional) Verificar BD temporal y egress hacia Anthropic:
python app/pre_start.py

# Levantar el servidor (crea las tablas y los usuarios semilla automáticamente):
uvicorn main:app --reload --port 8000
```

## Frontend

```bash
cd frontend
npm install
npm run dev
```

Por defecto corre en `http://localhost:5173`, apuntando a
`VITE_API_URL=http://localhost:8000/api` (ver `frontend/.env`).

## Decisiones de arquitectura ya cerradas (ver historial de diseño)

- Hosting: red interna, solo VPN — sin exposición pública.
- Ingesta: Exchange Server 2019 on-prem vía EWS + Kerberos (keytab),
  con fallback de subida manual del Excel desde la UI.
- IA (Anthropic): solo recibe agregados (counts, %, promedios) — nunca
  `solicitante` ni `incident_txt` crudo. Ver `app/services/ai_insights.py`.
- Roles: sin inicio de sesión se trabaja siempre como Admin. El rol Gerencia
  (solo lectura, sin PII en sus respuestas) sigue en el código del backend,
  pero hoy no se usa porque no hay forma de entrar como Gerencia.
- Categorización: clasificador por keywords en tabla editable
  `category_keywords`, con corrección manual desde
  `PATCH /tickets/{id}/categoria` y reglas reordenables desde la UI de
  administración (`prioridad_regla`).
- Auditoría: tabla `data_processing_log`, trazabilidad exigida por la
  Ley 21.719 (vigencia plena: 1 de diciembre de 2026).
- Dashboard: tarjetas "Total Solicitudes", "Total Prioridad Media",
  "Total Prioridad Alta", "Horas Transcurridas" (suma de cierre-creación
  de tickets cerrados) y "Promedio Horas Soporte" (esa suma / total de
  tickets del período).
- Alerta de tickets sin "Hora de cierre": no entran en el cálculo de
  Horas Transcurridas/Soporte. Se muestran con ícono ⚠ en la tabla
  (columna "Hora de cierre") y se corrigen manualmente desde ahí
  (`PATCH /tickets/{id}/cierre`). El dashboard muestra un banner con el
  conteo total si hay alguno pendiente.
- Carga manual de Excel: pantalla en `/admin/upload-excel` (solo Admin),
  respaldo si la ingesta automática por correo no procesó el archivo del
  mes.
- Dominio real de producción: `https://informesoporte.presidencia.cl`
  (configurado en `CORS_ORIGINS_RAW`).

## Pendiente / a definir según tu entorno real

- Confirmar con el equipo de AD: SPN registrado para `HTTP/<EWS_SERVER>`
  contra la cuenta de servicio, y que el host del backend pueda obtener
  ticket Kerberos (vía keytab) contra el KDC.
- Confirmar reglas de firewall: egress hacia `api.anthropic.com:443` y
  hacia el KDC (puerto 88) desde la red donde corre el backend.
- Revisar `app/services/category_classifier.py` / tabla
  `category_keywords`: la semilla de reglas es un punto de partida,
  se espera que crezca con las correcciones manuales reales de TI.
