from fastapi import APIRouter
from app.carts.routers.cart_settings import router as cart_settings
from app.carts.routers.cart.guest import router as guest_cart_router
from app.carts.routers.cart.registered import router as registered_cart_router
from app.carts.routers.currency import router as currency_router


main_router = APIRouter()
main_router.include_router(registered_cart_router)
main_router.include_router(guest_cart_router)
main_router.include_router(cart_settings)
main_router.include_router(currency_router)

