from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # OpenAI (ChatGPT)
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"  # Modelo econômico e eficiente
    
    # Google Cloud (Gemini TTS)
    GOOGLE_APPLICATION_CREDENTIALS: str = ""
    GOOGLE_API_KEY: str = ""
    GCS_BUCKET_NAME: str = ""
    
    # Database (read-only for queries)
    DATABASE_URL: str = "postgresql://studible_user:studible_password@localhost:5432/studible"
    
    # Storage (MinIO for POC)
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin123"
    MINIO_USE_SSL: bool = False
    MINIO_BUCKET_PDFS: str = "books-pdfs"
    MINIO_BUCKET_AUDIOS: str = "podcasts-audios"
    
    # Agno Configuration
    AGNO_CONFIG_PATH: str = "./agno_config.yaml"
    
    # Webhook Secret (para autenticação com Backend Core)
    WEBHOOK_SECRET: str = "your-secret-key-change-in-production"
    
    # Backend Core URL (para webhooks)
    CORE_API_URL: str = "http://localhost:8000"
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": True,
        "extra": "ignore"
    }

settings = Settings()

