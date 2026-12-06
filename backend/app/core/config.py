from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "sqlite:///./orbit.db"
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-sonnet-5-5"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    cors_origins: str = "http://localhost:3000"
    embedding_backend: str = "auto"  # auto | local | openai | none
    dense_min_score: float = 0.6  # cosine floor so unrelated chunks are not returned as "semantic" hits
    demo_mode: bool = False  # read-only public demo: samples preloaded, writes blocked


@lru_cache
def get_settings() -> Settings:
    return Settings()
