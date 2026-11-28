"""Application configuration using environment variables."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # LLM
    llm_api_key: str = ""
    llm_api_base: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o"

    # Weather
    weather_api_key: str = ""
    weather_api_type: str = "openweathermap"

    # Map (Amap / Gaode)
    amap_api_key: str = ""

    # Database
    database_url: str = "sqlite:///./travel_planner.db"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
