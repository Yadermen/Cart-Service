from typing import List, Optional
from sqlalchemy.future import select
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError


from app.carts.models import Currency
from app.carts.schemas.currency import CurrencyCreate, CurrencyUpdate, CurrencyResponse
from app.database import async_sessionmaker_

class CurrencyCRUD:

    @staticmethod
    async def get_all_active() -> List[CurrencyResponse]:
        async with async_sessionmaker_() as session:
            stmt = select(Currency).filter_by(is_active=True)
            result = await session.execute(stmt)
            currencies = result.scalars().all()
            return [CurrencyResponse.model_validate(currency) for currency in currencies]

    @staticmethod
    async def get_currency_by_id(currency_id: int) -> Optional[CurrencyResponse]:
        async with async_sessionmaker_() as session:
            stmt = select(Currency).filter_by(id=currency_id)
            result = await session.execute(stmt)
            currency = result.scalars().first()

            if currency is None:
                return None

            return CurrencyResponse.model_validate(currency)

    @staticmethod
    async def get_currency_by_code(currency_code: str) -> Optional[CurrencyResponse]:
        async with async_sessionmaker_() as session:
            stmt = select(Currency).filter_by(code=currency_code.upper())
            result = await session.execute(stmt)
            currency = result.scalars().first()

            if currency is None:
                return None

            return CurrencyResponse.model_validate(currency)

    @staticmethod
    async def get_default_currency() -> Optional[CurrencyResponse]:
        async with async_sessionmaker_() as session:
            stmt = select(Currency).filter_by(is_default=True)
            result = await session.execute(stmt)
            currency = result.scalar_one_or_none()

            if currency is None:
                return None

            return CurrencyResponse.model_validate(currency)

    @staticmethod
    async def create_currency(currency: CurrencyCreate) -> CurrencyResponse:
        async with async_sessionmaker_() as session:
            try:
                if currency.is_default:
                    await session.execute(
                        update(Currency)
                        .where(Currency.is_default == True)
                        .values(is_default=False)
                    )

                db_currency = Currency(
                    code=currency.code.upper(),
                    symbol=currency.symbol,
                    is_active=currency.is_active,
                    is_default=currency.is_default
                )

                session.add(db_currency)
                await session.commit()
                await session.refresh(db_currency)
                return CurrencyResponse.model_validate(db_currency)

            except IntegrityError:
                await session.rollback()
                raise ValueError(f"Currency with code '{currency.code}' already exists")

    @staticmethod
    async def update_currency(currency_id: int, currency_update: CurrencyUpdate) -> Optional[CurrencyResponse]:
        async with async_sessionmaker_() as session:
            stmt = select(Currency).filter_by(id=currency_id)
            result = await session.execute(stmt)
            db_currency = result.scalars().first()

            if not db_currency:
                return None

            if currency_update.is_default:
                await session.execute(
                    update(Currency)
                    .where(Currency.is_default == True)
                    .values(is_default=False)
                )

            update_data = currency_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_currency, field, value)

            await session.commit()
            await session.refresh(db_currency)
            return CurrencyResponse.model_validate(db_currency)

    @staticmethod
    async def deactivate_currency(currency_id: int) -> Optional[CurrencyResponse]:
        async with async_sessionmaker_() as session:
            stmt = select(Currency).filter_by(id=currency_id)
            result = await session.execute(stmt)
            db_currency = result.scalars().first()

            if not db_currency:
                return None

            if db_currency.is_default:
                raise ValueError("Cannot deactivate default currency")

            db_currency.is_active = False
            await session.commit()
            await session.refresh(db_currency)
            return CurrencyResponse.model_validate(db_currency)

    @staticmethod
    async def activate_currency(currency_id: int) -> Optional[CurrencyResponse]:
        async with async_sessionmaker_() as session:
            stmt = select(Currency).filter_by(id=currency_id)
            result = await session.execute(stmt)
            db_currency = result.scalars().first()

            if not db_currency:
                return None

            db_currency.is_active = True
            await session.commit()
            await session.refresh(db_currency)
            return CurrencyResponse.model_validate(db_currency)

    @staticmethod
    async def set_default_currency(currency_id: int) -> Optional[CurrencyResponse]:
        async with async_sessionmaker_() as session:
            stmt = select(Currency).filter_by(id=currency_id)
            result = await session.execute(stmt)
            db_currency = result.scalars().first()

            if not db_currency:
                return None

            if not db_currency.is_active:
                raise ValueError("Cannot set inactive currency as default")

            await session.execute(
                update(Currency)
                .where(Currency.is_default == True)
                .values(is_default=False)
            )

            db_currency.is_default = True
            await session.commit()
            await session.refresh(db_currency)
            return CurrencyResponse.model_validate(db_currency)

