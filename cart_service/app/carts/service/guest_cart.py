import logging
from typing import  Dict, Any, Optional

from app.carts.cache.guest_cart import CartCacheService

logger = logging.getLogger(__name__)


class CartManager:

    @staticmethod
    async def merge_carts(anonymous_session_id: str, user_id: int) -> bool:
        try:
            cart_service = CartCacheService()

            anonymous_items = await cart_service.get_cart_items(anonymous_session_id)
            if not anonymous_items:
                logger.info(f"Anonymous cart {anonymous_session_id} is empty, merge is not required")
                return True

            user_session_key = f"user_{user_id}"
            user_items = await cart_service.get_cart_items(user_session_key) or []

            merged_items = {}

            for item in user_items:
                product_id = item.get('product_id')
                if product_id:
                    merged_items[product_id] = item

            for item in anonymous_items:
                product_id = item.get('product_id')
                if not product_id:
                    continue

                if product_id in merged_items:
                    current_qty = merged_items[product_id].get('quantity', 0)
                    additional_qty = item.get('quantity', 0)
                    merged_items[product_id]['quantity'] = current_qty + additional_qty
                    logger.info(f"Merged product_id={product_id}, total quantity: {merged_items[product_id]['quantity']}")
                else:
                    merged_items[product_id] = item
                    logger.info(f"Added new product product_id={product_id}")

            final_items = list(merged_items.values())
            success = await cart_service.set_cart_items(user_session_key, final_items)

            if success:
                await cart_service.clear_cart(anonymous_session_id)
                logger.info(f"Carts successfully merged for user {user_id}")
            else:
                logger.error(f"Error saving merged cart for user {user_id}")

            return success

        except Exception as e:
            logger.error(f"Error merging carts for user {user_id}: {e}")
            return False

    @staticmethod
    async def transfer_cart_to_user(session_id: str, user_id: int) -> bool:
        try:
            items = await CartCacheService.get_cart_items(session_id)
            if not items:
                logger.info(f"Anonymous cart {session_id} is empty, transfer is not required")
                return True

            user_session_key = f"user_{user_id}"
            success = await CartCacheService.set_cart_items(user_session_key, items)

            if success:
                await CartCacheService.clear_cart(session_id)
                logger.info(f"Cart successfully transferred from session {session_id} to user {user_id}")
            else:
                logger.error(f"Error transferring cart for user {user_id}")

            return success

        except Exception as e:
            logger.error(f"Error transferring cart for user {user_id}: {e}")
            return False

    @staticmethod
    async def get_user_cart(user_id: int) -> Optional[Dict[str, Any]]:
        try:
            user_session_key = f"user_{user_id}"
            return await CartCacheService.get_cart_summary(user_session_key)

        except Exception as e:
            logger.error(f"Error retrieving cart for user {user_id}: {e}")
            return None

    @staticmethod
    async def clear_user_cart(user_id: int) -> bool:
        try:
            user_session_key = f"user_{user_id}"
            success = await CartCacheService.clear_cart(user_session_key)

            if success:
                logger.info(f"User {user_id}'s cart successfully cleared")
            else:
                logger.error(f"Error clearing cart for user {user_id}")

            return success

        except Exception as e:
            logger.error(f"Error clearing cart for user {user_id}: {e}")
            return False

    @staticmethod
    async def add_item_to_user_cart(user_id: int, product_id: int, quantity: int = 1, **kwargs) -> bool:
        try:
            user_session_key = f"user_{user_id}"
            item_data = {
                'product_id': product_id,
                'quantity': quantity,
                **kwargs
            }

            success = await CartCacheService.add_item(user_session_key, product_id, quantity, **item_data)

            if success:
                logger.info(f"Product {product_id} added to user {user_id}'s cart")
            else:
                logger.error(f"Error adding product {product_id} to user {user_id}'s cart")

            return success

        except Exception as e:
            logger.error(f"Error adding product to user {user_id}'s cart: {e}")
            return False
