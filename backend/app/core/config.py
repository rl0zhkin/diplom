from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", env_file=".env", extra="ignore")

    app_name: str = "Marketplace Monitoring API"
    version: str = "0.1.0"
    debug: bool = False
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/monitoring"


settings = Settings()
