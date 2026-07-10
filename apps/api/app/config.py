from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    database_url: str = Field(
        default="postgresql+psycopg://retro:retro@localhost:5432/retro_atlas"
    )
    api_cors_origins: str = Field(default="http://localhost:3000,http://localhost:5173")
    log_level: str = Field(default="INFO")
    default_page_size: int = Field(default=10)
    max_page_size: int = Field(default=100)

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.api_cors_origins.split(",") if o.strip()]


settings = Settings()
