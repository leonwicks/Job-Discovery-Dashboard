from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://jobdiscovery:jobdiscovery@localhost:5432/jobdiscovery"
    admin_api_key: str = "change-me"
    ai_schema_version: int = 1
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

@lru_cache
def settings() -> Settings: return Settings()
