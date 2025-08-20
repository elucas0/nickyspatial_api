from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # CORS Configuration
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",  # Default Create React App port
        "http://127.0.0.1:3000",
    ]
    
    # Directory Configuration
    BASE_PROCESSING_DIR: Path = Path("temp_sessions")
    TEMP_OUTPUT_DIR: Path = Path("temp_output_artifacts")
    
    # API Configuration
    API_VERSION: str = "1.0.0"
    API_TITLE: str = "NickySpatial Geo-processing API"
    API_DESCRIPTION: str = "API for performing geo-spatial analysis using the nickyspatial library."
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Global instance
settings = Settings()

# Ensure directories exist
settings.BASE_PROCESSING_DIR.mkdir(parents=True, exist_ok=True)
settings.TEMP_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)