from pydantic import BaseModel, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class InferenceSettings(BaseModel):
    """Cómo llegar al servidor de inferencia (llama.cpp)."""

    base_url: str = "http://127.0.0.1:8080"
    timeout_seconds: float = 60.0
    api_key: SecretStr | None = None


class Settings(BaseSettings):
    """Configuración global. Se lee del archivo .env o de variables CIANI_*.

    El doble guion bajo marca un grupo: CIANI_INFERENCE__BASE_URL
    llega a settings.inference.base_url.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="CIANI_",
        env_nested_delimiter="__",
        extra="ignore",
    )

    environment: str = "dev"
    inference: InferenceSettings = InferenceSettings()
