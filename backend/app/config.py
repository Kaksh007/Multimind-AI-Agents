from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "MultiMind AI"
    app_env: str = "development"
    frontend_origin: str = "http://localhost:3000"

    groq_api_key: str | None = None
    tavily_api_key: str | None = None

    search_timeout_seconds: float = 12.0
    search_max_results: int = 5
    research_concurrency: int = 5

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
