from fastapi import  Request, HTTPException

from app.carts.middleware.guest_cart import get_cart_session_id

async def get_session_id(request: Request) -> str:
    session_id = getattr(request.state, 'cart_session_id', None)
    if not session_id:
        raise HTTPException(status_code=400, detail="Cart session not found")
    return session_id

async def get_cart_session(request: Request) -> str:
    session_id = get_cart_session_id(request)
    if not session_id:
        raise ValueError("Cart session not found")
    return session_id