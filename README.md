# Análisis de Soporte

Ver [`SETUP.md`](./SETUP.md) para instrucciones de arranque, variables
de entorno y decisiones de arquitectura ya cerradas (hosting, ingesta de
correo, roles, categorización, cumplimiento Ley 21.719).

## Base de datos

El proyecto usa una **base de datos temporal SQLite** (sin servidor externo).
Se recrea vacía —con usuarios semilla— en cada arranque del backend, por lo
que **los datos se pierden al reiniciar**. Detalles en
[`SETUP.md`](./SETUP.md#base-de-datos-temporal-sqlite).

## Acceso

**No hay inicio de sesión ni contraseña**: la aplicación abre directo en el
dashboard con permisos de Administrador. Ver [`SETUP.md`](./SETUP.md#sin-inicio-de-sesión).
