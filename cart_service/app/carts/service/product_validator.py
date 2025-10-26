import logging
from typing import List, Dict, Any

from app.carts.cache.guest_cart import CartCacheService

logger = logging.getLogger(__name__)

class ProductValidator:
    @staticmethod
    async def validate_product(product_id: int) -> Dict[str, Any]:
        # TODO: Интеграция с сервисом товаров
        # Пример запроса к базе данных или другому микросервису:
        #
        # try:
        #     async with get_db_session() as session:
        #         product = await session.get(Product, product_id)
        #         if not product:
        #             return {'exists': False, 'available': False}
        #
        #         return {
        #             'exists': True,
        #             'available': product.is_available and product.stock > 0,
        #             'current_price': float(product.price),
        #             'name': product.name,
        #             'image_url': product.image_url,
        #             'stock': product.stock
        #         }
        # except Exception as e:
        #     logger.error(f"Ошибка при валидации товара {product_id}: {e}")
        #     return {'exists': False, 'available': False}

        # Заглушка для разработки
        logger.warning(f"Validation stub used for product {product_id}")
        return {
            'exists': True,
            'available': True,
            'current_price': 100.0,
            'name': f'Товар {product_id}',
            'image_url': None,
            'stock': 10
        }

    @staticmethod
    async def validate_cart_items(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not items:
            return []

        validated_items = []

        for item in items:
            try:
                product_id = item.get('product_id')
                if not product_id:
                    logger.warning("Product without product_id skipped during validation")
                    continue
                validation = await ProductValidator.validate_product(product_id)

                if validation.get('exists') and validation.get('available'):
                    requested_qty = item.get('quantity', 1)
                    available_stock = validation.get('stock', 0)

                    if requested_qty > available_stock:
                        logger.warning(f"Product {product_id}: requested {requested_qty}, available {available_stock}")
                        item['quantity'] = available_stock
                        if available_stock == 0:
                            continue

                    item.update({
                        'current_price': validation['current_price'],
                        'name': validation['name'],
                        'image_url': validation['image_url'],
                        'available_stock': available_stock
                    })

                    validated_items.append(item)
                    logger.debug(f"Product {product_id} successfully validated")
                else:
                    logger.warning(f"Product {product_id} is unavailable or does not exist")

            except Exception as e:
                logger.error(f"Error while validating product: {e}")
                continue

        logger.info(f"Validation completed: {len(validated_items)} out of {len(items)} items passed validation")
        return validated_items

    @staticmethod
    async def check_cart_availability(session_id: str) -> Dict[str, Any]:
        try:
            cart_service = CartCacheService()
            items = await cart_service.get_cart_items(session_id)

            if not items:
                return {
                    'all_available': True,
                    'unavailable_items': [],
                    'total_items': 0
                }

            validated_items = await ProductValidator.validate_cart_items(items)
            unavailable_count = len(items) - len(validated_items)

            if unavailable_count > 0:
                await cart_service.set_cart_items(session_id, validated_items)

            return {
                'all_available': unavailable_count == 0,
                'unavailable_items': unavailable_count,
                'total_items': len(items),
                'valid_items': len(validated_items)
            }

        except Exception as e:
            logger.error(f"Error checking availability of cart {session_id}: {e}")
            return {
                'all_available': False,
                'unavailable_items': 0,
                'total_items': 0,
                'error': str(e)
            }