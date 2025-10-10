"""
Configuration management for intelligence layer
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""

    # Database settings
    qdrant_host: str = Field(default="localhost", env="QDRANT_HOST")
    qdrant_port: int = Field(default=6333, env="QDRANT_PORT")

    redis_host: str = Field(default="localhost", env="REDIS_HOST")
    redis_port: int = Field(default=6379, env="REDIS_PORT")
    redis_password: Optional[str] = Field(default=None, env="REDIS_PASSWORD")

    neo4j_uri: str = Field(default="bolt://localhost:7687", env="NEO4J_URI")
    neo4j_user: str = Field(default="neo4j", env="NEO4J_USER")
    neo4j_password: str = Field(default="password", env="NEO4J_PASSWORD")

    postgres_host: str = Field(default="localhost", env="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, env="POSTGRES_PORT")
    postgres_db: str = Field(default="cappy", env="POSTGRES_DB")
    postgres_user: str = Field(default="postgres", env="POSTGRES_USER")
    postgres_password: str = Field(default="password", env="POSTGRES_PASSWORD")

    # Model settings
    embedding_model: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2", env="EMBEDDING_MODEL"
    )
    device: str = Field(default="cuda", env="DEVICE")

    # Ollama settings
    ollama_base_url: str = Field(
        default="http://localhost:11434", env="OLLAMA_BASE_URL"
    )
    ollama_model: str = Field(default="llama3.2:3b", env="OLLAMA_MODEL")

    # API settings
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8001, env="API_PORT")

    # Monitoring
    prometheus_port: int = Field(default=9090, env="PROMETHEUS_PORT")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Allow extra fields to be ignored


def load_config() -> Dict[str, Any]:
    """
    Load configuration from YAML file and environment variables.

    Returns:
        Dictionary containing all configuration
    """
    # Load settings from env
    settings = Settings()

    # Load YAML config
    config_path = Path(__file__).parent.parent / "config" / "settings.yaml"

    with open(config_path, "r") as f:
        yaml_config = yaml.safe_load(f)

    # Merge with environment variables
    yaml_config["databases"]["qdrant"]["host"] = settings.qdrant_host
    yaml_config["databases"]["qdrant"]["port"] = settings.qdrant_port
    yaml_config["databases"]["redis"]["host"] = settings.redis_host
    yaml_config["databases"]["redis"]["port"] = settings.redis_port
    yaml_config["databases"]["neo4j"]["uri"] = settings.neo4j_uri
    yaml_config["databases"]["neo4j"]["user"] = settings.neo4j_user
    yaml_config["databases"]["neo4j"]["password"] = settings.neo4j_password
    yaml_config["databases"]["postgresql"]["host"] = settings.postgres_host
    yaml_config["databases"]["postgresql"]["port"] = settings.postgres_port
    yaml_config["databases"]["postgresql"]["database"] = settings.postgres_db
    yaml_config["databases"]["postgresql"]["user"] = settings.postgres_user
    yaml_config["databases"]["postgresql"]["password"] = settings.postgres_password

    yaml_config["models"]["embedding"]["name"] = settings.embedding_model
    yaml_config["models"]["embedding"]["device"] = settings.device

    return yaml_config


# Global config instance
config = load_config()
