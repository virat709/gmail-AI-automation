import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Business Process Automation"
    GOOGLE_API_KEY: str
    GROQ_API_KEY: str | None = None
    EMAIL_USER: str
    EMAIL_PASSWORD: str
    DATABASE_URL: str = "sqlite:///./sql_app.db"

    class Config:
        env_file = ".env"

settings = Settings()
