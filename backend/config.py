from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    APP_NAME: str = "LifeLink AI"
    APP_ENV: str = "development"
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALGORITHM: str = "HS256"

    DATABASE_URL: str
    REDIS_URL: str = "redis://localhost:6379/0"

    # AWS Core
    AWS_REGION: str = "ap-south-1"
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_SECRET_NAME: str = ""

    # AWS Bedrock
    BEDROCK_REGION: str = "us-east-1"
    BEDROCK_MODEL_ID: str = "anthropic.claude-3-5-sonnet-20241022-v2:0"
    BEDROCK_HAIKU_MODEL_ID: str = "anthropic.claude-3-haiku-20240307-v1:0"
    BEDROCK_KB_ID: str = ""

    # AWS SNS / SES
    SNS_REGION: str = "ap-south-1"
    SNS_SENDER_ID: str = "LIFELINK"
    SES_REGION: str = "ap-south-1"
    SES_SENDER_EMAIL: str = "noreply@lifelink.ai"

    RATE_LIMIT_PER_MINUTE: int = 100
    SENSITIVE_RATE_LIMIT_PER_MINUTE: int = 20
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000"]

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()