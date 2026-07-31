from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = Field(default="postgresql+psycopg://retro:retro@localhost:5432/retro_atlas")
    api_cors_origins: str = Field(default="http://localhost:3000,http://localhost:5173")
    log_level: str = Field(default="INFO")
    default_page_size: int = Field(default=10)
    max_page_size: int = Field(default=100)

    # Supabase auth (GoTrue). Tokens are HS256-signed with the project JWT secret.
    # When the secret is absent, auth is disabled and every request is anonymous.
    supabase_jwt_secret: str | None = Field(default=None)
    supabase_jwt_audience: str = Field(default="authenticated")

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.api_cors_origins.split(",") if o.strip()]

    @property
    def auth_enabled(self) -> bool:
        return bool(self.supabase_jwt_secret)


settings = Settings()
