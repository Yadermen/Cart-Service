import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response as StarletteResponse

from app.carts.cache.guest_cart import CartCacheService
from app.config import get_cookie_config

logger = logging.getLogger(__name__)





class CartSessionMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        session_id = request.cookies.get(get_cookie_config().CART_SESSION_COOKIE_NAME)
        if session_id:
            cart_exists = await CartCacheService.exists(session_id)
            if not cart_exists:
                session_id = None
                logger.debug("Cart session expired or not found, will create new one")

        if not session_id:
            session_id = await CartCacheService.create_session()
            logger.debug(f"Created new cart session: {session_id}")

        request.state.cart_session_id = session_id

        response = await call_next(request)

        if isinstance(response, StarletteResponse):
            current_cookie = request.cookies.get(get_cookie_config().CART_SESSION_COOKIE_NAME)
            if current_cookie != session_id:
                response.set_cookie(
                    key=get_cookie_config().CART_SESSION_COOKIE_NAME,
                    value=session_id,
                    max_age=get_cookie_config().CART_COOKIE_MAX_AGE,
                    httponly=get_cookie_config().CART_COOKIE_HTTPONLY,
                    secure=get_cookie_config().CART_COOKIE_SECURE,
                    samesite=get_cookie_config().CART_COOKIE_SAMESITE
                )
                logger.debug(f"Set cart session cookie: {session_id}")
            await CartCacheService.extend_ttl(session_id)
        return response


def get_cart_session_id(request: Request) -> str:
    return getattr(request.state, 'cart_session_id', None)


