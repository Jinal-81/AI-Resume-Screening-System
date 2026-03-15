from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Resume Screening API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    DATABASE_URL: str = "postgresql://admin:secretpassword@localhost:5432/ai_resume_db" # Default for local run. Docker will override this.

    class Config:
        env_file = ".env"

settings = Settings()
