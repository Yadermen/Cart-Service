import logging


from app.carts.cache.currency import ExchangeRateCacheService
from app.carts.service.exchange_rate.frankfurter_provider import FrankfurterProvider
from app.carts.schemas.currency import CurrencyResponse

logger = logging.getLogger(__name__)


async def get_or_fetch_rate(from_currency: str, to_currency: str) -> str | None:
    if from_currency == to_currency:
        return "1.0"


    cached = await ExchangeRateCacheService.get_rate(from_currency, to_currency)
    if cached:
        logger.info(f"[Rate] Redis hit {from_currency}->{to_currency} = {cached}")
        return cached


    fresh = await FrankfurterProvider.fetch_rate(from_currency, to_currency)
    if fresh:
        await ExchangeRateCacheService.set_rate(from_currency, to_currency, fresh)
        await ExchangeRateCacheService.set_backup_rate(from_currency, to_currency, fresh)
        logger.info(f"[Rate] API success {from_currency}->{to_currency} = {fresh}")
        return fresh


    backup = await ExchangeRateCacheService.get_backup_rate(from_currency, to_currency)
    if backup:
        logger.warning(f"[Rate] Used backup! {from_currency}->{to_currency} = {backup}")
        return backup


    logger.error(f"[Rate] Failed to resolve rate {from_currency}->{to_currency}")
    return None


async def convert_amount(amount: float, from_currency: CurrencyResponse, to_currency: CurrencyResponse) -> float:
    if from_currency.code == to_currency.code:
        return amount

    rate = await get_or_fetch_rate(from_currency.code, to_currency.code)
    if rate is None:
        return amount

    return amount * float(rate)