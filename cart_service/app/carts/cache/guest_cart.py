import logging
import json
import uuid
from typing import Optional, List, Dict, Any
import redis.asyncio as redis
from redis import RedisError

from app.config import get_cache_config, get_redis_url

logger = logging.getLogger(__name__)
cache_settings = get_cache_config()
redis_client = redis.from_url(get_redis_url(), decode_responses=True)




def _get_cart_key(session_id: str) -> str:
    return f"cart:{session_id}"


async def create_cart_session() -> str:
    return str(uuid.uuid4())


async def set_cart_items(session_id: str, items: List[Dict[str, Any]], ttl: int = get_cache_config().CART_TTL) -> bool:
    key = _get_cart_key(session_id)

    try:
        items_json = json.dumps(items, ensure_ascii=False)
        await redis_client.set(key, items_json, ex=ttl)
        logger.debug(f"Set cart for session {session_id}: {len(items)} items")
        return True
    except (ConnectionError, TimeoutError, RedisError, TypeError) as e:
        logger.error(f"Failed to set cart for session {session_id}: {e}")
        return False


async def get_cart_items(session_id: str) -> Optional[List[Dict[str, Any]]]:
    key = _get_cart_key(session_id)

    try:
        items_json = await redis_client.get(key)
        if not items_json:
            return []

        items = json.loads(items_json)
        logger.debug(f"Got cart for session {session_id}: {len(items)} items")
        return items
    except (ConnectionError, TimeoutError, RedisError, json.JSONDecodeError) as e:
        logger.error(f"Failed to get cart for session {session_id}: {e}")
        return None


async def add_cart_item(session_id: str, product_id: int, quantity: int = 1,
                        price_at_add: float = 0.0, **item_data) -> bool:
    items = await get_cart_items(session_id)
    if items is None:
        return False

    existing_item_index = None
    for i, item in enumerate(items):
        if item.get('product_id') == product_id:
            existing_item_index = i
            break

    if existing_item_index is not None:
        items[existing_item_index]['quantity'] += quantity
        logger.debug(f"Updated quantity for product {product_id} in session {session_id}")
    else:
        new_item = {
            'product_id': product_id,
            'quantity': quantity,
            'price_at_add': price_at_add,
            **item_data
        }
        items.append(new_item)
        logger.debug(f"Added new product {product_id} to session {session_id}")

    return await set_cart_items(session_id, items)


async def update_cart_item(session_id: str, product_id: int, quantity: int) -> bool:
    items = await get_cart_items(session_id)
    if items is None:
        return False

    updated = False
    for item in items:
        if item.get('product_id') == product_id:
            if quantity <= 0:
                items.remove(item)
                logger.debug(f"Removed product {product_id} from session {session_id}")
            else:
                item['quantity'] = quantity
                logger.debug(f"Updated product {product_id} quantity to {quantity} in session {session_id}")
            updated = True
            break

    if not updated:
        logger.warning(f"Product {product_id} not found in cart for session {session_id}")
        return False

    return await set_cart_items(session_id, items)


async def remove_cart_item(session_id: str, product_id: int) -> bool:
    return await update_cart_item(session_id, product_id, 0)


async def clear_cart(session_id: str) -> bool:
    return await set_cart_items(session_id, [])


async def get_cart_summary(session_id: str) -> Optional[Dict[str, Any]]:
    items = await get_cart_items(session_id)
    if items is None:
        return None

    total_items = sum(item.get('quantity', 0) for item in items)
    total_price = sum(
        item.get('price_at_add', 0) * item.get('quantity', 0)
        for item in items
    )

    return {
        'session_id': session_id,
        'items': items,
        'total_items': total_items,
        'total_price': round(total_price, 2),
        'items_count': len(items)
    }


async def cart_exists(session_id: str) -> bool:
    key = _get_cart_key(session_id)

    try:
        exists = await redis_client.exists(key)
        return bool(exists)
    except (ConnectionError, TimeoutError, RedisError) as e:
        logger.error(f"Failed to check cart existence for session {session_id}: {e}")
        return False


async def get_cart_ttl(session_id: str) -> Optional[int]:
    key = _get_cart_key(session_id)

    try:
        ttl = await redis_client.ttl(key)
        return ttl if ttl > 0 else None
    except (ConnectionError, TimeoutError, RedisError) as e:
        logger.error(f"Failed to get cart TTL for session {session_id}: {e}")
        return None


async def extend_cart_ttl(session_id: str, ttl: int = get_cache_config().CART_TTL) -> bool:
    key = _get_cart_key(session_id)

    try:
        await redis_client.expire(key, ttl)
        logger.debug(f"Extended cart TTL for session {session_id} to {ttl}s")
        return True
    except (ConnectionError, TimeoutError, RedisError) as e:
        logger.error(f"Failed to extend cart TTL for session {session_id}: {e}")
        return False


class CartCacheService:

    @staticmethod
    async def create_session() -> str:
        return await create_cart_session()

    @staticmethod
    async def get_cart(session_id: str) -> Optional[Dict[str, Any]]:
        return await get_cart_summary(session_id)

    @staticmethod
    async def get_cart_items(session_id: str) -> Optional[List[Dict[str, Any]]]:
        return await get_cart_items(session_id)

    @staticmethod
    async def set_cart_items(session_id: str, items: List[Dict[str, Any]], ttl: int = get_cache_config().CART_TTL) -> bool:
        return await set_cart_items(session_id, items, ttl)

    @staticmethod
    async def add_item(session_id: str, product_id: int, quantity: int = 1,
                       price_at_add: float = 0.0, **item_data) -> bool:
        return await add_cart_item(session_id, product_id, quantity, price_at_add, **item_data)

    @staticmethod
    async def update_item(session_id: str, product_id: int, quantity: int) -> bool:
        return await update_cart_item(session_id, product_id, quantity)

    @staticmethod
    async def remove_item(session_id: str, product_id: int) -> bool:
        return await remove_cart_item(session_id, product_id)

    @staticmethod
    async def clear_cart(session_id: str) -> bool:
        return await clear_cart(session_id)

    @staticmethod
    async def exists(session_id: str) -> bool:
        return await cart_exists(session_id)

    @staticmethod
    async def get_cart_ttl(session_id: str) -> Optional[int]:
        return await get_cart_ttl(session_id)

    @staticmethod
    async def extend_ttl(session_id: str, ttl: int = get_cache_config().CART_TTL) -> bool:
        return await extend_cart_ttl(session_id, ttl)

    @staticmethod
    async def get_cart_summary(session_id: str) -> Optional[Dict[str, Any]]:
        return await get_cart_summary(session_id)