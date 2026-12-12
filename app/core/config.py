"""Application configuration using Pydantic Settings."""
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "AI IT Support Ticket Classifier"
    app_version: str = "0.1.0"
    debug: bool = False

    aws_region: str = "us-east-1"
    bedrock_model_id: str = "anthropic.claude-3-haiku-20240307-v1:0"
    bedrock_embedding_model_id: str = "amazon.titan-embed-text-v2:0"

    sops_dir: Path = Path("data/sops")
    embedding_dim: int = 384
    top_k_results: int = 3
    similarity_threshold: float = 0.3

    ticket_categories: list[str] = [
        "hardware",
        "software",
        "network",
        "access",
        "email",
        "printer",
        "vpn",
        "application",
        "database",
        "security",
        "other",
    ]

    host: str = "0.0.0.0"
    port: int = 8000


settings = Settings()