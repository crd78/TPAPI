from pydantic_settings import BaseSettings
from pydantic import ConfigDict
import secrets

class Settings(BaseSettings):
    PROJECT_NAME: str = "EcoTrack API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    DATABASE_URL: str = "sqlite:///./ecotrack.db"
    
    # Generate a secret key if not provided
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    model_config = ConfigDict(case_sensitive=True, env_file=".env")

settings = Settings()