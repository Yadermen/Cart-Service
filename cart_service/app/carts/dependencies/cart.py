from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.carts.service import cart as cart_service
from app import database as db_config


async def get_crud(
    session: AsyncSession = Depends(db_config.get_async_session),
) -> cart_service.CartCRUD:
    return cart_service.CartCRUD(session)
