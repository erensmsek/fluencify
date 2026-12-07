from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Uygulama ayarları. Değerler ortam değişkenlerinden (.env) okunur."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://fluencify:fluencify@localhost:5432/fluencify"
    test_database_url: str = (
        "postgresql+psycopg://fluencify:fluencify@localhost:5432/fluencify_test"
    )

    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    jwt_ttl_minutes: int = 60
    cookie_name: str = "fluencify_token"
    cookie_secure: bool = False

    login_max_failures: int = 5
    login_lock_minutes: int = 5

    content_dir: str = "/content"
    content_include_drafts: bool = False
    # Geliştirme: content/_examples görevleri de yüklensin mi (P02-T09)
    content_include_examples: bool = False

    worker_poll_seconds: float = 2.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
