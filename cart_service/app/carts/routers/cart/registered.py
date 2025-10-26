from fastapi import APIRouter, Depends, HTTPException
import logging

from app import auth as user_auth
from app.carts.dependencies import cart as cart_dependency
from app.carts.schemas import cart as cart_shema
from app.carts.service import cart as cart_service
from app.carts.service.cart_settings import CartSettingsCRUD
from app.carts.service.exchange_rate.currency import CurrencyCRUD
from app.carts.service.exchange_rate.rate_service import convert_amount
from app.carts.service.product_validator import ProductValidator

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Register Cart Service"], prefix="/cart")


@router.get("", response_model=cart_shema.CartResponse)
async def get_cart(
        db: cart_service.CartCRUD = Depends(cart_dependency.get_crud),
        current_user: user_auth.TokenData = Depends(user_auth.get_current_user),
):
    cart_settings, *_ = await CartSettingsCRUD.get_or_create(current_user.user_id)
    target_currency = await CurrencyCRUD.get_currency_by_code(cart_settings.currency_code)
    default_currency = await CurrencyCRUD.get_default_currency()

    items = await db.get_cart_items(current_user.user_id)

    if items:
        items_for_validation = [
            {
                'product_id': item.product_id if hasattr(item, 'product_id') else item.product_id,
                'quantity': item.quantity if hasattr(item, 'quantity') else item.quantity or 1
            }
            for item in items
        ]

        validated_items = await ProductValidator.validate_cart_items(items_for_validation)

        if len(validated_items) != len(items):
            logger.info(
                f"Removed {len(items) - len(validated_items)} unavailable items from user {current_user.user_id} cart")

        if target_currency.code != default_currency.code:
            for item in validated_items:
                if 'current_price' in item:
                    item['current_price'] = await convert_amount(
                        item['current_price'], default_currency, target_currency
                    )

        items = validated_items

    summary_data = await db.get_cart_summary(current_user.user_id)
    summary = cart_shema.CartSummaryResponse(**summary_data)

    return cart_shema.CartResponse(items=items, summary=summary)


@router.post("", response_model=cart_shema.CartItemResponse)
async def add_item(
        item: cart_shema.CartItemCreate,
        db: cart_service.CartCRUD = Depends(cart_dependency.get_crud),
        current_user: user_auth.TokenData = Depends(user_auth.get_current_user),
):
    product_validation = await ProductValidator.validate_product(item.product_id)

    if not product_validation.get('exists'):
        raise HTTPException(status_code=404, detail="Product not found")

    if not product_validation.get('available'):
        raise HTTPException(status_code=400, detail="Product not available")

    available_stock = product_validation.get('stock', 0)
    if item.quantity > available_stock:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient stock. Available: {available_stock}"
        )

    item_data = item.model_dump()
    item_data.update({
        'current_price': product_validation['current_price'],
        'name': product_validation['name'],
        'image_url': product_validation['image_url']
    })

    new_item = await db.add_cart_item(item, current_user.user_id)

    cart_settings, *_ = await CartSettingsCRUD.get_or_create(current_user.user_id)
    target_currency = await CurrencyCRUD.get_currency_by_code(cart_settings.currency_code)
    default_currency = await CurrencyCRUD.get_default_currency()

    if target_currency.code != default_currency.code:
        if hasattr(new_item, 'price'):
            new_item.price = await convert_amount(new_item.price, default_currency, target_currency)

    return new_item


@router.patch("/{product_id}", response_model=cart_shema.CartItemResponse)
async def update_item(
        product_id: int,
        new_quantity: cart_shema.CartItemUpdate,
        db: cart_service.CartCRUD = Depends(cart_dependency.get_crud),
        current_user: user_auth.TokenData = Depends(user_auth.get_current_user),
):
    product_validation = await ProductValidator.validate_product(product_id)

    if not product_validation.get('exists'):
        raise HTTPException(status_code=404, detail="Product not found")

    if not product_validation.get('available'):
        raise HTTPException(status_code=400, detail="Product not available")

    update_data = new_quantity.model_dump(exclude_unset=True)
    if 'quantity' in update_data:
        available_stock = product_validation.get('stock', 0)
        if update_data['quantity'] > available_stock:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock. Available: {available_stock}"
            )

        if update_data['quantity'] <= 0:
            await db.delete_cart_item(product_id, current_user.user_id)
            return {"detail": "Item removed from cart"}

    item = await db.update_cart_item(product_id, update_data, current_user.user_id)

    cart_settings, *_ = await CartSettingsCRUD.get_or_create(current_user.user_id)
    target_currency = await CurrencyCRUD.get_currency_by_code(cart_settings.currency_code)
    default_currency = await CurrencyCRUD.get_default_currency()

    if target_currency.code != default_currency.code:
        if hasattr(item, 'price'):
            item.price = await convert_amount(item.price, default_currency, target_currency)

    return item


@router.delete("/clear", response_model=dict)
async def clear_user_cart(
        db: cart_service.CartCRUD = Depends(cart_dependency.get_crud),
        current_user: user_auth.TokenData = Depends(user_auth.get_current_user),
):
    count = await db.clear_cart(current_user.user_id)
    logger.info(f"Cleared cart for user {current_user.user_id}: removed {count} items")
    return {"detail": f"Cleared {count} items"}


@router.delete("/{product_id}", response_model=dict)
async def delete_item(
        product_id: int,
        db: cart_service.CartCRUD = Depends(cart_dependency.get_crud),
        current_user: user_auth.TokenData = Depends(user_auth.get_current_user),
):
    await db.delete_cart_item(product_id, current_user.user_id)
    logger.info(f"Item {product_id} removed from user {current_user.user_id} cart")
    return {"detail": "Item deleted"}


@router.get("/validate", response_model=dict)
async def validate_cart(
        current_user: user_auth.TokenData = Depends(user_auth.get_current_user),
):
    validation_result = await ProductValidator.check_cart_availability(str(current_user.user_id))

    return {
        "cart_valid": validation_result.get('all_available', False),
        "total_items": validation_result.get('total_items', 0),
        "valid_items": validation_result.get('valid_items', 0),
        "unavailable_items": validation_result.get('unavailable_items', 0),
        "message": "Cart is valid" if validation_result.get('all_available') else "Cart contains unavailable items"
    }