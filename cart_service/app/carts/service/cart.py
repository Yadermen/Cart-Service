from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import delete, select, update, func, outerjoin
from sqlalchemy.ext.asyncio import AsyncSession

from app.carts import models as cart_model
from app.carts.schemas import  cart as cart_shema
from app.carts.models import Currency, CartItem, CartSettings


class CartCRUD:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_cart_items(self, user_id: int) -> list[cart_shema.CartItemResponse | dict[str, str]]:
        default_currency = select(Currency.code).filter_by(is_default=True)

        stmt = (
            select(
                CartItem,
                func.coalesce(CartSettings.currency_code, default_currency).label("currency_code")
            )
            .select_from(
                outerjoin(CartItem, CartSettings, CartItem.user_id == CartSettings.user_id)
            )
            .where(CartItem.user_id == user_id)
        )

        result = await self.db.execute(stmt)
        return [
            cart_shema.CartItemResponse.model_validate(item)
            for item in result.scalars().all()
        ]

    async def get_cart_item(
        self, product_id: int, user_id: int
    ) -> cart_model.CartItem | None:
        stmt = select(cart_model.CartItem).filter_by(
            product_id=product_id, user_id=user_id
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def add_cart_item(
        self, item: cart_shema.CartItemCreate, user_id: int,
    ) -> cart_model.CartItem:
        stmt = select(cart_model.CartItem).filter_by(
            user_id=user_id, product_id=item.product_id
        )
        result = await self.db.execute(stmt)
        existing_item = result.scalar_one_or_none()

        if existing_item:
            existing_item.quantity += item.quantity
            await self.db.commit()
            await self.db.refresh(existing_item)
            return existing_item

        new_item = cart_model.CartItem(
            product_id=item.product_id,
            quantity=item.quantity,
            price_at_add=Decimal(str(item.price_at_add)),
            user_id=user_id,
        )
        self.db.add(new_item)
        await self.db.commit()
        await self.db.refresh(new_item)
        return new_item

    async def update_cart_item(
        self, product_id: int, update_data: dict, user_id: int
    ) -> cart_model.CartItem | None:
        item = await self.get_cart_item(product_id, user_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found",
            )
        stmt = (
            update(cart_model.CartItem)
            .where(
                (cart_model.CartItem.product_id == product_id)
                & (cart_model.CartItem.user_id == user_id)
            )
            .values(**update_data)
            .returning(cart_model.CartItem)
        )
        result = await self.db.execute(stmt)
        updated_item = result.scalar_one_or_none()
        await self.db.commit()
        return updated_item

    async def delete_cart_item(
        self, product_id: int, user_id: int
    ) -> cart_model.CartItem | None:
        item = await self.get_cart_item(product_id, user_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found",
            )
        await self.db.delete(item)
        await self.db.commit()
        return item

    async def clear_cart(self, user_id: int) -> int:
        items = await self.get_cart_items(user_id)
        count = len(items)
        stmt = delete(cart_model.CartItem).filter_by(user_id=user_id)
        await self.db.execute(stmt)
        await self.db.commit()
        return count

    async def get_cart_summary(self, user_id: int) -> dict[str, Decimal | int]:
        items = await self.get_cart_items(user_id)
        total_items = sum((item.quantity for item in items), start=0)
        total_price = sum(
            (item.quantity * item.price_at_add for item in items),
            start=0,
        )
        return {
            "total_items": total_items,
            "total_price": total_price,
        }
