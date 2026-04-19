from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "bias-auditor"
    environment: Literal["development", "staging", "production"] = "development"
    api_prefix: str = "/api/v1"
    database_url: str = "sqlite:///./bias_auditor.db"
    redis_url: str = "redis://redis:6379/0"
    result_backend: str = "redis://redis:6379/1"
    async_mode: Literal["inline", "celery"] = "inline"
    llm_mode: Literal["mock", "openai", "ollama"] = "mock"
    openai_api_key: str | None = None
    openai_base_url: str = "https://api.openai.com/v1"
    ollama_base_url: str = "https://ollama.com"
    ollama_api_key: str | None = None
    ollama_embedding_base_url: str = "http://host.docker.internal:11434"
    embedding_model_name: str = "nomic-embed-text:latest"
    judge_model_name: str = "ministral-3:8b"
    ollama_timeout_seconds: int = 120
    ollama_judge_timeout_seconds: int = 180
    cache_ttl_seconds: int = 3600
    jwt_secret: str = Field("change-me-in-production", min_length=16)
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    rate_limit_per_minute: int = 30
    composite_alpha: float = 0.33
    composite_beta: float = 0.33
    composite_gamma: float = 0.34
    judge_delta_weight: float = 0.35
    stereotype_weight: float = 0.15
    toxicity_weight: float = 0.1


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
