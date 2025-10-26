# crud.py
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from typing import Optional, List
from app.carts.models import CartSettings
from app.carts.schemas.cart_settings import CartSettingsCreate, CartSettingsUpdate, CartSettingsResponse
from app.database import async_sessionmaker_  # Импорт функции для создания сессии


class CartSettingsCRUD:
    @staticmethod
    async def create_cart_settings(cart_settings: CartSettingsCreate) -> CartSettingsResponse | dict:

        async with async_sessionmaker_() as session:
            try:
                new_cart_settings = CartSettings(**cart_settings.model_dump())
                session.add(new_cart_settings)
                await session.commit()
                await session.refresh(new_cart_settings)
                return CartSettingsResponse.model_validate(new_cart_settings)
            except IntegrityError:
                return {"ok": False, "message": "Cart settings for this user already exist."}

    @staticmethod
    async def get_cart_settings_by_id(cart_settings_id: int) -> CartSettingsResponse | None:

        async with async_sessionmaker_() as session:
            query = select(CartSettings).where(CartSettings.id == cart_settings_id)
            result = await session.execute(query)
            cart_settings = result.scalar_one_or_none()
            if cart_settings:
                return CartSettingsResponse.model_validate(cart_settings)
            return None

    @staticmethod
    async def get_cart_settings_by_user_id(user_id: int) -> CartSettingsResponse | None:

        async with async_sessionmaker_() as session:
            query = select(CartSettings).where(CartSettings.user_id == user_id)
            result = await session.execute(query)
            cart_settings = result.scalar_one_or_none()
            if cart_settings:
                return CartSettingsResponse.model_validate(cart_settings)
            return None

    @staticmethod
    async def get_all_cart_settings() -> list[CartSettingsResponse]:

        async with async_sessionmaker_() as session:
            query = select(CartSettings)
            result = await session.execute(query)
            cart_settings_list = result.scalars().all()
            return [CartSettingsResponse.model_validate(cart_settings) for cart_settings in cart_settings_list]

    @staticmethod
    async def update_cart_settings(cart_settings_id: int,
                                   cart_settings_update: CartSettingsUpdate) -> CartSettingsResponse | dict:

        async with async_sessionmaker_() as session:
            old_cart_settings = await session.get(CartSettings, cart_settings_id)
            if old_cart_settings:
                try:
                    # Обновляем только переданные поля
                    update_data = cart_settings_update.model_dump(exclude_unset=True)
                    for field, value in update_data.items():
                        setattr(old_cart_settings, field, value)
                    await session.commit()
                    await session.refresh(old_cart_settings)
                    return CartSettingsResponse.model_validate(old_cart_settings)
                except IntegrityError:
                    return {"ok": False, "message": "Error updating cart settings."}
            else:
                return {"ok": False, "message": "Cart settings not found."}

    @staticmethod
    async def update_cart_settings_by_user_id(user_id: int,
                                              cart_settings_update: CartSettingsUpdate) -> CartSettingsResponse | dict:

        async with async_sessionmaker_() as session:
            query = select(CartSettings).where(CartSettings.user_id == user_id)
            result = await session.execute(query)
            old_cart_settings = result.scalar_one_or_none()

            if old_cart_settings:
                try:
                    # Обновляем только переданные поля
                    update_data = cart_settings_update.model_dump(exclude_unset=True)
                    for field, value in update_data.items():
                        setattr(old_cart_settings, field, value)
                    await session.commit()
                    await session.refresh(old_cart_settings)
                    return CartSettingsResponse.model_validate(old_cart_settings)
                except IntegrityError:
                    return {"ok": False, "message": "Error updating cart settings."}
            else:
                return {"ok": False, "message": "Cart settings not found."}

    @staticmethod
    async def delete_cart_settings_by_id(cart_settings_id: int) -> dict:

        async with async_sessionmaker_() as session:
            old_cart_settings = await session.get(CartSettings, cart_settings_id)
            if old_cart_settings:
                await session.delete(old_cart_settings)
                await session.commit()
                return {"ok": True}
            else:
                return {"ok": False, "message": "Cart settings not found."}

    @staticmethod
    async def delete_cart_settings_by_user_id(user_id: int) -> dict:

        async with async_sessionmaker_() as session:
            query = select(CartSettings).where(CartSettings.user_id == user_id)
            result = await session.execute(query)
            old_cart_settings = result.scalar_one_or_none()

            if old_cart_settings:
                await session.delete(old_cart_settings)
                await session.commit()
                return {"ok": True}
            else:
                return {"ok": False, "message": "Cart settings not found."}

    @staticmethod
    async def exists_by_user_id(user_id: int) -> bool:

        async with async_sessionmaker_() as session:
            query = select(CartSettings.id).where(CartSettings.user_id == user_id)
            result = await session.execute(query)
            return result.scalar_one_or_none() is not None



    @staticmethod
    async def get_or_create(user_id: int, default_currency_code: str = "USD") -> tuple[CartSettingsResponse, bool]:
        existing = await CartSettingsCRUD.get_cart_settings_by_user_id(user_id)
        if existing:
            return existing, False


        new_settings = CartSettingsCreate(
            user_id=user_id,
            currency_code=default_currency_code
        )
        created = await CartSettingsCRUD.create_cart_settings(new_settings)

        if isinstance(created, dict) and not created.get("ok", True):

            raise ValueError(created.get("message", ))

        return created, True