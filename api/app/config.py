import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = os.getenv("DATABASE_URL", 'postgresql://postgres:postgres@localhost:5432/resollect')
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379/0")
    DATA_DIR: str = os.getenv("DATA_DIR", "/data")
    BROKER_URL: str = REDIS_URL
    CELERY_BACKEND: str = os.getenv("CELERY_BACKEND", REDIS_URL)
    BASE_URL: str = os.getenv("BASE_URL", "http://localhost:8000")
    class Config:
        env_file = "../../.env"

settings = Settings()
