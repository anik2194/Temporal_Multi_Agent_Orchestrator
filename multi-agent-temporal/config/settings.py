from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    TEMPORAL_HOST: str = Field(default="localhost")
    TEMPORAL_PORT: int = Field(default=7233)
    TASK_QUEUE: str = Field(default="multi-agent-queue")
    WORKER_NAME: str = Field(default="multi-agent-worker")
    SANDBOX_RUNTIME: str = Field(default="docker")
    TRACE_BACKEND: str = Field(default="json")
    TRACE_DIR: str = Field(default="./traces")
    JWT_SECRET: str = Field(default="")

    PLANNER_TIMEOUT: int = Field(default=30)
    EXECUTOR_TIMEOUT: int = Field(default=120)
    REVIEWER_TIMEOUT: int = Field(default=30)
    RETRY_LIMIT: int = Field(default=3)

    API_HOST: str = Field(default="0.0.0.0")
    API_PORT: int = Field(default=8000)


settings = Settings()
