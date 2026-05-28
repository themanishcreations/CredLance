from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Credlance API"
    environment: str = "development"
    database_url: str = "sqlite+aiosqlite:///./credlance.db"
    allowed_origins: str = "http://localhost:3000"
    clerk_secret_key: str | None = None
    openai_api_key: str | None = None
    deepseek_api_key: str | None = None
    github_token: str | None = None
    huggingface_api_key: str | None = None
    ocr_space_api_key: str | None = None
    screenshotone_api_key: str | None = None
    supabase_url: str | None = None
    supabase_service_role_key: str | None = None
    supabase_bucket: str = "resume-uploads"
    exchangerate_base_url: str = "https://api.exchangerate.host"

    model_config = SettingsConfigDict(env_file="../.env", env_file_encoding="utf-8", extra="ignore")

    @property
    def origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
