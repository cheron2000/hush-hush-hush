from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_path: Path = Path("./video_studio.db")
    output_dir: Path = Path("./outputs")
    blender_path: str = ""
    ffmpeg_path: str = ""
    llm_provider: str = "openai"
    llm_api_key: str = ""
    llm_model: str = ""
    tts_provider: str = ""
    tts_api_key: str = ""
    tts_model: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
