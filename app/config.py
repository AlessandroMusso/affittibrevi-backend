from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", populate_by_name=True)

    DATABASE_URL: str = "postgresql+psycopg2://app:app@localhost:5432/affittibrevi"

    # S3: legge i nomi Railway (ENDPOINT, ACCESS_KEY_ID, ...) con fallback ai nomi S3_*
    S3_ENDPOINT: str = Field(default="http://localhost:9000", alias="ENDPOINT")
    S3_ACCESS_KEY: str = Field(default="minioadmin", alias="ACCESS_KEY_ID")
    S3_SECRET_KEY: str = Field(default="minioadmin", alias="SECRET_ACCESS_KEY")
    S3_BUCKET: str = Field(default="affittibrevi", alias="BUCKET")
    S3_REGION: str = Field(default="us-east-1", alias="REGION")

    SUPABASE_URL: str = ""
    SUPABASE_JWT_SECRET: str = ""
    SUPABASE_ANON_KEY: str = ""
    SUPABASE_JWT_AUDIENCE: str = "authenticated"
    BACKEND_CORS_ORIGINS: str = '["http://localhost:3000"]'
    FRONTEND_URL: str = "http://localhost:3000"

    SMTP_HOST: str = "localhost"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "noreply@example.com"
    SENDGRID_API_KEY: str = ""
    ENV: str = "dev"
    SECRET_KEY: str = "change-me"


settings = Settings()
