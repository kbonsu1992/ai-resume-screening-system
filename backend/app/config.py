from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root .env (shared by Docker Compose and scripts/setup-env)
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_ENV_CANDIDATES = (
    _PROJECT_ROOT / ".env",
    Path(__file__).resolve().parents[1] / ".env",
)
_env_file = next((p for p in _ENV_CANDIDATES if p.exists()), _PROJECT_ROOT / ".env")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_env_file),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    max_resume_chars: int = 12_000

    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_from_email: str | None = None
    smtp_from_name: str = "Hiring Team"
    smtp_use_tls: bool = True
    rejection_email_subject: str = "Update on your application for {job_title}"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8080,http://127.0.0.1:8080"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
