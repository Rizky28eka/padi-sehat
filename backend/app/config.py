from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Konfigurasi dari variabel lingkungan atau .env. Nilai rahasia tidak punya bawaan."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = ""
    secret_key: str = ""
    confidence_threshold: float = 0.0


def get_settings() -> Settings:
    return Settings()
