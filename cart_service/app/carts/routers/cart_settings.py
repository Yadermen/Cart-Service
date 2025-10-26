from fastapi import APIRouter, HTTPException, status
from typing import List
from app.carts.service.cart_settings import CartSettingsCRUD
from app.carts.schemas.cart_settings import (
    CartSettingsCreate,
    CartSettingsUpdate,
    CartSettingsResponse
)

router = APIRouter(
    prefix="/cart-settings",
    tags=["Cart Settings"]
)


@router.post(
    "/create",
    response_model=CartSettingsResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create cart settings",
    description="Creates new cart settings for a user"
)
async def create_cart_settings(cart_settings: CartSettingsCreate):
    result = await CartSettingsCRUD.create_cart_settings(cart_settings)

    if isinstance(result, dict) and not result.get("ok", True):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result.get("message", "Failed to create cart settings")
        )

    return result


@router.get(
    "/get-by-id/{cart_settings_id}",
    response_model=CartSettingsResponse,
    summary="Get cart settings by ID",
    description="Returns cart settings by their ID"
)
async def get_cart_settings_by_id(cart_settings_id: int):
    cart_settings = await CartSettingsCRUD.get_cart_settings_by_id(cart_settings_id)

    if not cart_settings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart settings not found"
        )

    return cart_settings


@router.get(
    "/get-by-user/{user_id}",
    response_model=CartSettingsResponse,
    summary="Get cart settings by user ID",
    description="Returns cart settings for a specific user"
)
async def get_cart_settings_by_user_id(user_id: int):
    cart_settings = await CartSettingsCRUD.get_cart_settings_by_user_id(user_id)

    if not cart_settings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart settings not found for this user"
        )

    return cart_settings


@router.get(
    "/user/{user_id}/get-or-create",
    response_model=CartSettingsResponse,
    summary="Get or create cart settings",
    description="Returns existing cart settings or creates new ones with a default currency"
)
async def get_or_create_cart_settings(
        user_id: int,
        default_currency_code: str = "USD"
):
    try:
        cart_settings, created = await CartSettingsCRUD.get_or_create(
            user_id=user_id,
            default_currency_code=default_currency_code
        )
        return cart_settings
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get(
    "/get-all",
    response_model=List[CartSettingsResponse],
    summary="Get all cart settings",
    description="Returns a list of all cart settings"
)
async def get_all_cart_settings():
    return await CartSettingsCRUD.get_all_cart_settings()


@router.put(
    "/{cart_settings_id}",
    response_model=CartSettingsResponse,
    summary="Update cart settings by ID",
    description="Updates cart settings by their ID"
)
async def update_cart_settings(
        cart_settings_id: int,
        cart_settings_update: CartSettingsUpdate
):
    result = await CartSettingsCRUD.update_cart_settings(
        cart_settings_id,
        cart_settings_update
    )

    if isinstance(result, dict) and not result.get("ok", True):
        if "не найдены" in result.get("message", ""):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=result.get("message")
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("message")
            )

    return result


@router.put(
    "/user/{user_id}",
    response_model=CartSettingsResponse,
    summary="Update cart settings by user ID",
    description="Updates cart settings for a specific user"
)
async def update_cart_settings_by_user_id(
        user_id: int,
        cart_settings_update: CartSettingsUpdate
):
    result = await CartSettingsCRUD.update_cart_settings_by_user_id(
        user_id,
        cart_settings_update
    )

    if isinstance(result, dict) and not result.get("ok", True):
        if "не найдены" in result.get("message", ""):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=result.get("message")
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("message")
            )

    return result


@router.delete(
    "/delete-by-id/{cart_settings_id}",
    summary="Delete cart settings by ID",
    description="Deletes cart settings by their ID"
)
async def delete_cart_settings_by_id(cart_settings_id: int):
    result = await CartSettingsCRUD.delete_cart_settings_by_id(cart_settings_id)

    if not result.get("ok", False):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result.get("message", "Cart settings not found")
        )

    return {"message": "Cart settings successfully deleted"}


@router.delete(
    "/delete-by-user/{user_id}",
    summary="Delete cart settings by user ID",
    description="Deletes cart settings for a specific user"
)
async def delete_cart_settings_by_user_id(user_id: int):
    result = await CartSettingsCRUD.delete_cart_settings_by_user_id(user_id)

    if not result.get("ok", False):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result.get("message", "Cart settings not found")
        )

    return {"message": "Cart settings successfully deleted"}


@router.get(
    "/check-exists/{user_id}",
    response_model=dict,
    summary="Check if cart settings exist",
    description="Checks whether cart settings exist for a user"
)
async def check_cart_settings_exists(user_id: int):
    exists = await CartSettingsCRUD.exists_by_user_id(user_id)
    return {"user_id": user_id, "exists": exists}


