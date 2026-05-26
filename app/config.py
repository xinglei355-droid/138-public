from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/expense_rules_db"
    TEST_DATABASE_URL: Optional[str] = None
    JWT_SECRET_KEY: str = "dev-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    MOCK_API_KEY: str = "expense-service-mock-key-2024"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
