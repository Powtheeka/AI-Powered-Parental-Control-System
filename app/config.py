from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Application settings class, loads variables from the .env file.
    """
  
    DATABASE_URL: str 


    FIREBASE_CREDENTIALS_PATH: str


    SECRET_KEY: str

    model_config = SettingsConfigDict(
        # Specify the .env file to load
        env_file=".env", 
        # Environment variable names are case-sensitive
        case_sensitive=True,
        # Ignore variables in .env that aren't defined here
        extra="ignore" 
    )

@lru_cache 
def get_settings() -> Settings:
    """
    Caches the Settings object to ensure it is only loaded once 
    per application lifecycle.
    """
    return Settings()

# Global access point for settings
settings = get_settings()