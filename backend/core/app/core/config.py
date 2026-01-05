from pydantic_settings import BaseSettings
from typing import Literal

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://studible_user:studible_password@localhost:5432/studible"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    WEBHOOK_SECRET: str = "your-secret-key-change-in-production"  # Secret para validar webhooks
    
    # Storage
    STORAGE_TYPE: Literal["minio", "supabase", "gcs"] = "minio"
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin123"
    MINIO_USE_SSL: bool = False
    MINIO_BUCKET_PDFS: str = "books-pdfs"
    MINIO_BUCKET_AUDIOS: str = "podcasts-audios"
    
    # API URLs
    AGENTS_API_URL: str = "http://localhost:8001"
    CORE_API_URL: str = "http://localhost:8000"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

