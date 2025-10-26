import httpx
import logging

logger = logging.getLogger(__name__)


class FrankfurterProvider:
    BASE_URL = "https://api.frankfurter.app"

    @staticmethod
    async def fetch_rate(from_currency: str, to_currency: str) -> str | None:
        if from_currency == to_currency:
            return "1.0"

        url = f"{FrankfurterProvider.BASE_URL}/latest?from={from_currency}&to={to_currency}"

        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(url)
                response.raise_for_status()
                data = response.json()
                rate = data["rates"].get(to_currency)
                return str(rate) if rate is not None else None
        except Exception as e:
            logger.error(f"[Frankfurter] API error {from_currency}->{to_currency}: {e}")
            return None
