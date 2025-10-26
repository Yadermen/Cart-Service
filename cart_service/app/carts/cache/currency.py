import redis.asyncio as redis
import logging
from decimal import Decimal
from typing import Optional, Union
from redis import RedisError

from app.config import get_cache_config


logger = logging.getLogger(__name__)
cache_settings = get_cache_config()
redis_client = redis.from_url("redis://localhost:6379/0", decode_responses=True)



def _get_main_key(from_currency: str, to_currency: str) -> str:
    return f"exchange_rate:{from_currency}_TO_{to_currency}"


def _get_backup_key(from_currency: str, to_currency: str) -> str:
    return f"exchange_rate_backup:{from_currency}_TO_{to_currency}"


async def set_rate(from_currency: str, to_currency: str, rate: Union[str, Decimal], ttl: int = cache_settings.MAIN_TTL) -> bool:
    if from_currency == to_currency:
        return True

    key = _get_main_key(from_currency, to_currency)
    rate_str = str(rate)

    try:
        await redis_client.set(key, rate_str, ex=ttl)
        logger.debug(f"Set rate {from_currency}->{to_currency}: {rate_str} (TTL: {ttl}s)")
        return True
    except (ConnectionError, TimeoutError, RedisError) as e:
        logger.error(f"Failed to set rate {from_currency}->{to_currency}: {e}")
        return False


async def set_backup_rate(from_currency: str, to_currency: str, rate: Union[str, Decimal]) -> bool:
    if from_currency == to_currency:
        return True

    key = _get_backup_key(from_currency, to_currency)
    rate_str = str(rate)

    try:
        await redis_client.set(key, rate_str, ex=cache_settings.BACKUP_TTL)
        logger.debug(f"Set backup rate {from_currency}->{to_currency}: {rate_str}")
        return True
    except (ConnectionError, TimeoutError, RedisError) as e:
        logger.error(f"Failed to set backup rate {from_currency}->{to_currency}: {e}")
        return False


async def get_rate(from_currency: str, to_currency: str) -> Optional[str]:
    if from_currency == to_currency:
        return "1.0"

    key = _get_main_key(from_currency, to_currency)

    try:
        rate = await redis_client.get(key)
        if rate:
            logger.debug(f"Got rate {from_currency}->{to_currency}: {rate}")
        return rate
    except (ConnectionError, TimeoutError, RedisError) as e:
        logger.error(f"Failed to get rate {from_currency}->{to_currency}: {e}")
        return None


async def get_backup_rate(from_currency: str, to_currency: str) -> Optional[str]:
    if from_currency == to_currency:
        return "1.0"

    key = _get_backup_key(from_currency, to_currency)

    try:
        rate = await redis_client.get(key)
        if rate:
            logger.debug(f"Got backup rate {from_currency}->{to_currency}: {rate}")
        return rate
    except (ConnectionError, TimeoutError, RedisError) as e:
        logger.error(f"Failed to get backup rate {from_currency}->{to_currency}: {e}")
        return None


async def exists_rate(from_currency: str, to_currency: str) -> bool:
    if from_currency == to_currency:
        return True

    key = _get_main_key(from_currency, to_currency)

    try:
        exists = await redis_client.exists(key)
        return bool(exists)
    except (ConnectionError, TimeoutError, RedisError) as e:
        logger.error(f"Failed to check rate existence {from_currency}->{to_currency}: {e}")
        return False


async def exists_backup_rate(from_currency: str, to_currency: str) -> bool:
    if from_currency == to_currency:
        return True

    key = _get_backup_key(from_currency, to_currency)

    try:
        exists = await redis_client.exists(key)
        return bool(exists)
    except (ConnectionError, TimeoutError, RedisError) as e:
        logger.error(f"Failed to check backup rate existence {from_currency}->{to_currency}: {e}")
        return False


async def get_ttl(from_currency: str, to_currency: str) -> Optional[int]:
    if from_currency == to_currency:
        return None

    key = _get_main_key(from_currency, to_currency)

    try:
        ttl = await redis_client.ttl(key)
        return ttl if ttl > 0 else None
    except (ConnectionError, TimeoutError, RedisError) as e:
        logger.error(f"Failed to get TTL {from_currency}->{to_currency}: {e}")
        return None


async def get_backup_ttl(from_currency: str, to_currency: str) -> Optional[int]:
    if from_currency == to_currency:
        return None

    key = _get_backup_key(from_currency, to_currency)

    try:
        ttl = await redis_client.ttl(key)
        return ttl if ttl > 0 else None
    except (ConnectionError, TimeoutError, RedisError) as e:
        logger.error(f"Failed to get backup TTL {from_currency}->{to_currency}: {e}")
        return None


async def delete_rate(from_currency: str, to_currency: str) -> bool:
    if from_currency == to_currency:
        return True

    main_key = _get_main_key(from_currency, to_currency)
    backup_key = _get_backup_key(from_currency, to_currency)

    try:
        deleted = await redis_client.delete(main_key, backup_key)
        logger.debug(f"Deleted {deleted} keys for {from_currency}->{to_currency}")
        return deleted > 0
    except (ConnectionError, TimeoutError, RedisError) as e:
        logger.error(f"Failed to delete rate {from_currency}->{to_currency}: {e}")
        return False



class ExchangeRateCacheService:


    @staticmethod
    async def set_rate(from_currency: str, to_currency: str, rate: Union[str, Decimal], ttl: int = cache_settings.MAIN_TTL) -> bool:
        return await set_rate(from_currency, to_currency, rate, ttl)

    @staticmethod
    async def set_backup_rate(from_currency: str, to_currency: str, rate: Union[str, Decimal]) -> bool:
        return await set_backup_rate(from_currency, to_currency, rate)

    @staticmethod
    async def get_rate(from_currency: str, to_currency: str) -> Optional[str]:
        return await get_rate(from_currency, to_currency)

    @staticmethod
    async def get_backup_rate(from_currency: str, to_currency: str) -> Optional[str]:
        return await get_backup_rate(from_currency, to_currency)

    @staticmethod
    async def exists_rate(from_currency: str, to_currency: str) -> bool:
        return await exists_rate(from_currency, to_currency)

    @staticmethod
    async def exists_backup_rate(from_currency: str, to_currency: str) -> bool:
        return await exists_backup_rate(from_currency, to_currency)

    @staticmethod
    async def get_ttl(from_currency: str, to_currency: str) -> Optional[int]:
        return await get_ttl(from_currency, to_currency)

    @staticmethod
    async def get_backup_ttl(from_currency: str, to_currency: str) -> Optional[int]:
        return await get_backup_ttl(from_currency, to_currency)

    @staticmethod
    async def delete_rate(from_currency: str, to_currency: str) -> bool:
        return await delete_rate(from_currency, to_currency)