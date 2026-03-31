from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    PROJECT_NAME: str = "Vintage Appraiser"
    DATABASE_URL: str = Field(default="postgresql://postgres:postgres@localhost:5432/vintage_appraiser")
    GEMINI_API_KEY: str | None = None
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding='utf-8', extra='ignore')

settings = Settings()
