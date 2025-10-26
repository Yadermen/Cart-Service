from fastapi import APIRouter, Depends,  HTTPException
from typing import Dict, Any
import logging

from app.carts.cache.guest_cart import CartCacheService
from app.carts.dependencies.guest_cart import get_session_id
from app.carts.service.product_validator import  ProductValidator
from app.carts.schemas.guest_cart import (
    AnonymousCartItemCreate,
    AnonymousCartItemUpdate,

)

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Guest Cart Service"], prefix="/guest-cart")





@router.get("", response_model=Dict[str, Any])
async def get_anonymous_cart(
        session_id: str = Depends(get_session_id)
):

    try:
        cart_summary = await CartCacheService.get_cart(session_id)

        if not cart_summary:
            return {
                "session_id": session_id,
                "items": [],
                "total_items": 0,
                "total_price": 0.0,
                "items_count": 0
            }

        if cart_summary.get("items"):
            validated_items = await ProductValidator.validate_cart_items(cart_summary["items"])
            if len(validated_items) != len(cart_summary["items"]):
                await CartCacheService.set_cart_items(session_id, validated_items)
                cart_summary = await CartCacheService.get_cart(session_id)

        logger.info(f"Retrieved cart for session {session_id}")
        return cart_summary

    except Exception as e:
        logger.error(f"Error getting cart for session {session_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get cart")


@router.post("/add", response_model=Dict[str, Any])
async def add_item_to_anonymous_cart(
        item: AnonymousCartItemCreate,
        session_id: str = Depends(get_session_id)
):
    try:
        product_validation = await ProductValidator.validate_product(item.product_id)

        if not product_validation.get('exists'):
            raise HTTPException(status_code=404, detail="Product not found")

        if not product_validation.get('available'):
            raise HTTPException(status_code=400, detail="Product not available")

        available_stock = product_validation.get('stock', 0)
        if item.quantity > available_stock:
            raise HTTPException(
                status_code=400,
                detail=f"Requested quantity {item.quantity} exceeds available stock {available_stock}"
            )

        item_data = {
            'name': product_validation.get('name'),
            'image_url': product_validation.get('image_url'),
            'current_price': product_validation.get('current_price')
        }

        success = await CartCacheService.add_item(
            session_id=session_id,
            product_id=item.product_id,
            quantity=item.quantity,
            price_at_add=product_validation.get('current_price', 0.0),
            **item_data
        )

        if not success:
            raise HTTPException(status_code=500, detail="Failed to add item to cart")
        updated_cart = await CartCacheService.get_cart(session_id)

        logger.info(f"Added item {item.product_id} to cart session {session_id}")
        return {
            "detail": "Item added to cart",
            "cart": updated_cart
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding item to cart for session {session_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to add item to cart")


@router.put("/update/{product_id}", response_model=Dict[str, Any])
async def update_item_in_anonymous_cart(
        product_id: int,
        update_data: AnonymousCartItemUpdate,
        session_id: str = Depends(get_session_id)
):
    try:
        product_validation = await ProductValidator.validate_product(product_id)

        if not product_validation.get('exists'):
            raise HTTPException(status_code=404, detail="Product not found")

        if not product_validation.get('available'):
            raise HTTPException(status_code=400, detail="Product not available")

        available_stock = product_validation.get('stock', 0)
        if update_data.quantity > available_stock:
            raise HTTPException(
                status_code=400,
                detail=f"Requested quantity {update_data.quantity} exceeds available stock {available_stock}"
            )

        success = await CartCacheService.update_item(
            session_id=session_id,
            product_id=product_id,
            quantity=update_data.quantity
        )

        if not success:
            raise HTTPException(status_code=404, detail="Item not found in cart")

        updated_cart = await CartCacheService.get_cart(session_id)

        logger.info(f"Updated item {product_id} in cart session {session_id}")
        return {
            "detail": "Item updated in cart",
            "cart": updated_cart
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating item in cart for session {session_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to update item in cart")


@router.delete("/remove/{product_id}", response_model=Dict[str, Any])
async def remove_item_from_anonymous_cart(
        product_id: int,
        session_id: str = Depends(get_session_id)
):
    try:
        success = await CartCacheService.remove_item(
            session_id=session_id,
            product_id=product_id
        )

        if not success:
            raise HTTPException(status_code=404, detail="Item not found in cart")

        updated_cart = await CartCacheService.get_cart(session_id)

        logger.info(f"Removed item {product_id} from cart session {session_id}")
        return {
            "detail": "Item removed from cart",
            "cart": updated_cart
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error removing item from cart for session {session_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to remove item from cart")


@router.delete("/clear", response_model=Dict[str, Any])
async def clear_anonymous_cart(
        session_id: str = Depends(get_session_id)
):
    try:
        cart_summary = await CartCacheService.get_cart(session_id)
        items_count = cart_summary.get("items_count", 0) if cart_summary else 0

        success = await CartCacheService.clear_cart(session_id)

        if not success:
            raise HTTPException(status_code=500, detail="Failed to clear cart")

        logger.info(f"Cleared cart for session {session_id}")
        return {
            "detail": f"Cleared {items_count} items from cart",
            "items_cleared": items_count
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error clearing cart for session {session_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to clear cart")


@router.get("/info", response_model=Dict[str, Any])
async def get_cart_info(
        session_id: str = Depends(get_session_id)
):
    try:
        cart_exists = await CartCacheService.exists(session_id)
        ttl = await CartCacheService.get_cart_ttl(session_id) if cart_exists else None

        return {
            "session_id": session_id,
            "exists": cart_exists,
            "ttl_seconds": ttl,
            "expires_in_hours": round(ttl / 3600, 2) if ttl else None
        }

    except Exception as e:
        logger.error(f"Error getting cart info for session {session_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get cart info")


@router.post("/validate", response_model=Dict[str, Any])
async def validate_cart_availability(
        session_id: str = Depends(get_session_id)
):
    try:
        validation_result = await ProductValidator.check_cart_availability(session_id)

        return {
            "session_id": session_id,
            "validation": validation_result
        }

    except Exception as e:
        logger.error(f"Error validating cart for session {session_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to validate cart")


@router.get("/session/new", response_model=Dict[str, str])
async def create_new_cart_session():
    try:
        session_id = await CartCacheService.create_session()

        logger.info(f"Created new cart session: {session_id}")
        return {
            "session_id": session_id,
            "detail": "New cart session created"
        }

    except Exception as e:
        logger.error(f"Error creating new cart session: {e}")
        raise HTTPException(status_code=500, detail="Failed to create new session")