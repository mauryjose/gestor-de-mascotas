# Archivo de configuración principal
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Optional

class Settings(BaseSettings):
    DB_HOST: str
    DB_USER: str
    DB_PASSWORD: Optional[str] = None
    DB_NAME: str
    DB_PORT: int = 3306

    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    SMTP_HOST: str
    SMTP_PORT: int
    SMTP_USER: str
    SMTP_PASSWORD: str
    EMAIL_FROM: str

    FRONTEND_URL: str
    ALLOWED_ORIGINS: str = "http://localhost:8000,http://127.0.0.1:8000"

    # Imagen por defecto para mascotas (configurable vía .env)
    PET_DEFAULT_IMAGE_URL: str | None = None

    # Esto indica el archivo .env
    model_config = SettingsConfigDict(env_file=".env")

# Crear instancia global de configuración
settings = Settings()
