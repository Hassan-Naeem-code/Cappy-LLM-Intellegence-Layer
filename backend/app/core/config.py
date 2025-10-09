from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # API Settings
    APP_NAME: str = "Cappy Intelligence Layer"
    DEBUG: bool = False
    API_V1_STR: str = "/api"
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 1 week
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    
    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://cappy-frontend.vercel.app"
    ]
    
    # Database URLs
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://cappy_user:cappy_password@localhost:5432/cappy")
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    NEO4J_URL: str = os.getenv("NEO4J_URL", "bolt://localhost:7687")
    NEO4J_URI: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USER: str = os.getenv("NEO4J_USER", "neo4j")
    NEO4J_PASSWORD: str = os.getenv("NEO4J_PASSWORD", "cappypassword")
    QDRANT_URL: str = os.getenv("QDRANT_URL", "http://localhost:6333")
    
    # OpenAI
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    
    # Token Limits
    DAILY_TOKEN_LIMIT: int = 1000
    PREMIUM_TOKEN_LIMIT: int = 10000
    
    # File Upload
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    UPLOAD_DIR: str = "uploads"
    ALLOWED_EXTENSIONS: List[str] = [".pdf", ".docx", ".txt", ".jpg", ".jpeg", ".png", ".gif"]
    
    # Intelligence Layer
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    CHAT_MODEL: str = "gpt-3.5-turbo"
    TEMPERATURE: float = 0.7
    MAX_TOKENS: int = 2000
    
    # Celery (for background tasks)
    CELERY_BROKER_URL: str = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND: str = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()