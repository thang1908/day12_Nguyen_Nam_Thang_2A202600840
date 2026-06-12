from __future__ import annotations

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", ".env.local"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    app_name: str = Field(default="My Production AI Agent", alias="APP_NAME")
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")

    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    database_url: str = Field(
        default="postgresql://agent:agent_password@localhost:5432/agent_db",
        alias="DATABASE_URL",
    )
    jwt_secret: str = Field(default="dev-jwt-secret-change-me", alias="JWT_SECRET")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(default=60, alias="JWT_EXPIRE_MINUTES")
    seed_admin_username: str = Field(default="student", alias="SEED_ADMIN_USERNAME")
    seed_admin_password: str = Field(default="demo123456", alias="SEED_ADMIN_PASSWORD")
    rate_limit_per_minute: int = Field(default=10, alias="RATE_LIMIT_PER_MINUTE")
    monthly_budget_usd: float = Field(default=10.0, alias="MONTHLY_BUDGET_USD")

    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")
    openai_temperature: float = Field(default=0.2, alias="OPENAI_TEMPERATURE")
    chatbot_system_prompt: str = Field(
        default="You are a helpful, concise chatbot. Answer naturally and remember the recent conversation.",
        alias="CHATBOT_SYSTEM_PROMPT",
    )
    allowed_origins: list[str] = Field(default=["*"], alias="ALLOWED_ORIGINS")
    max_history_messages: int = Field(default=20, alias="MAX_HISTORY_MESSAGES")

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def parse_allowed_origins(cls, value):
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @field_validator("log_level")
    @classmethod
    def normalize_log_level(cls, value: str) -> str:
        return value.upper()

    def validate_production(self):
        if self.environment == "production":
            if self.jwt_secret == "dev-jwt-secret-change-me":
                raise ValueError("JWT_SECRET must be changed in production")
            if not self.openai_api_key:
                raise ValueError("OPENAI_API_KEY must be set in production")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings().validate_production()


settings = get_settings()
