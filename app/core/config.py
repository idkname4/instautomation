from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "InstaAuto"
    ENVIRONMENT: str = "development"
    
    # Database
    DATABASE_URL: str
    
    # Redis
    REDIS_URL: str = "redis://redis:6379/0"
    
    # Security
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    # Instagram API
    INSTAGRAM_CLIENT_ID: str
    INSTAGRAM_CLIENT_SECRET: str
    INSTAGRAM_REDIRECT_URI: str
    
    # AWS
    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: str
    AWS_REGION: str = "us-east-1"
    S3_BUCKET: str
    
    # Sentry
    SENTRY_DSN: str | None = None
    
    # API Vendor Keys
    PIKA_API_KEY: str | None = None
    RUNWAY_API_KEY: str | None = None
    STABILITY_API_KEY: str | None = None
    
    # Rate Limits
    IG_PUBLISH_RATE_LIMIT: int = 25  # posts per day
    VENDOR_API_RATE_LIMIT: int = 100  # requests per hour
    
    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()