from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Base de datos temporal (SQLite). Se borra y se recrea en cada arranque
    # del backend: los datos NO persisten entre reinicios.
    # Vacío = archivo "infosoporte_temp.db" en la carpeta temporal del SO.
    TEMP_DB_PATH: str = ""

    # Sin inicio de sesión: todas las acciones se atribuyen a este usuario
    # Admin, que se crea en cada arranque (la BD parte vacía).
    DEFAULT_ADMIN_EMAIL: str = "admin@example.com"
    DEFAULT_GERENCIA_EMAIL: str = "gerencia@example.com"

    # IA (Anthropic) - solo se envian agregados, nunca PII
    ANTHROPIC_API_KEY: str

    # Exchange / Kerberos (ingesta de correo)
    EWS_SERVER: str = ""
    MAILBOX_ADDRESS: str = ""
    KEYTAB_PATH: str = ""
    KERBEROS_PRINCIPAL: str = ""
    ENABLE_EMAIL_INGESTION: bool = False

    # CORS - string separado por comas en el .env, sin JSON (evita el
    # problema de escaping de comillas en PowerShell).
    CORS_ORIGINS_RAW: str = "https://informesoporte.presidencia.cl"

    @property
    def CORS_ORIGINS(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS_RAW.split(",") if origin.strip()]


settings = Settings()
