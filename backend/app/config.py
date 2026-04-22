from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import Optional, Any


class Settings(BaseSettings):
    """Application configuration."""

    # App
    app_name: str = "FlowMind AI"
    version: str = "0.1.0"
    debug: bool = False
    environment: str = "development"
    log_level: str = "INFO"
    use_mock_llm: bool = False

    # LLM Configuration
    llm_provider: str = "openai"
    anthropic_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    model_name: str = "gpt-4o"

    # CORS
    allowed_origins: Any = ["http://localhost:3000", "http://localhost:5173", "http://localhost:5174"]

    # Email (SMTP)
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: Optional[str] = None
    smtp_password: Optional[str] = None
    smtp_from: Optional[str] = None

    # Slack
    slack_webhook_url: Optional[str] = None
    slack_default_channel: str = "#general"

    # Database
    database_url: str = "sqlite:///./flowmind.db"

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def parse_allowed_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    model_config = SettingsConfigDict(
        env_file=".env",
        env_list_separator=",",
        case_sensitive=False,
        extra="ignore"
    )


settings = Settings()
