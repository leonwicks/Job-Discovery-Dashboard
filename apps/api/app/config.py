from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://jobdiscovery:jobdiscovery@localhost:5432/jobdiscovery"
    admin_api_key: str = "change-me"
    cors_origins: str = "http://localhost:3000"
    ai_schema_version: int = 1
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

@lru_cache
def settings() -> Settings: return Settings()
