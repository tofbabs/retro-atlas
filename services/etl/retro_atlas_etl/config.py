from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ETLSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    database_url: str = Field(
        default="postgresql+psycopg://retro:retro@localhost:5432/retro_atlas"
    )
    etl_sources: str = Field(default="danluu,icco")
    etl_embeddings_enabled: bool = Field(default=False)
    etl_embeddings_model: str = Field(default="all-MiniLM-L6-v2")
    github_token: str | None = Field(default=None)
    icco_max_files: int = Field(default=20)

    @property
    def sources(self) -> list[str]:
        return [s.strip() for s in self.etl_sources.split(",") if s.strip()]


settings = ETLSettings()
