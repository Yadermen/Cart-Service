from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class DataBaseConfig(BaseSettings):

    POSTGRES_DB: str = "cart_service"
    POSTGRES_USER: str = "pstgrs"
    POSTGRES_PASSWORD: str = "postgres"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432

    ASYNC_DATABASE_URL: str = f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{DB_HOST}:{DB_PORT}/{POSTGRES_DB}"
    DATABASE_URL: str =  f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{DB_HOST}:{DB_PORT}/{POSTGRES_DB}"


    JWT_SECRET_KEY: str = "your-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding='utf-8')


class CacheSettings(BaseSettings):
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    REDIS_URL: Optional[str] = None

    EXCHANGE_RATE_PREFIX: str = "exchange_rate"
    BACKUP_RATE_PREFIX: str = "exchange_rate_backup"
    USER_CURRENCY_PREFIX: str = "user_currency"

    MAIN_TTL: int = 600
    BACKUP_TTL: int = 86400 * 7

    EXCHANGE_API_URL: str = "https://api.exchangerate-api.com/v4"
    EXCHANGE_API_KEY: Optional[str] = None

    FIXER_API_URL: str = "https://api.fixer.io/latest"
    FIXER_API_KEY: Optional[str] = None

    CURRENCYLAYER_API_URL: str = "http://api.currencylayer.com/live"
    CURRENCYLAYER_API_KEY: Optional[str] = None

    API_TIMEOUT_SECONDS: int = 10

    PRELOAD_ENABLED: bool = False
    PRELOAD_INTERVAL_MINUTES: int = 60

    CART_TTL: int = 7 * 24 * 60 * 60

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="CACHE_",
        case_sensitive=True,
        env_file_encoding='utf-8'
    )
class CookieSettings(BaseSettings):
    CART_SESSION_COOKIE_NAME: str  = "cart_session_id"
    CART_COOKIE_MAX_AGE: int = 7 * 24 * 60 * 60
    CART_COOKIE_HTTPONLY: bool = True
    CART_COOKIE_SECURE: bool = False
    CART_COOKIE_SAMESITE: str = "lax"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="COOKIE_",
        case_sensitive=True,
        env_file_encoding='utf-8'
    )

@lru_cache
def get_redis_url() -> str:
    config = get_cache_config()

    if config.REDIS_URL:
        return config.REDIS_URL

    auth_part = ""
    if config.REDIS_PASSWORD:
        auth_part = f":{config.REDIS_PASSWORD}@"

    return f"redis://{auth_part}{config.REDIS_HOST}:{config.REDIS_PORT}/{config.REDIS_DB}"


@lru_cache
def get_db_config():
    return DataBaseConfig()

@lru_cache
def get_cache_config():
    return CacheSettings()
@lru_cache
def get_cookie_config():
    return CookieSettings()


