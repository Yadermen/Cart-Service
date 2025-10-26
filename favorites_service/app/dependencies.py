from fastapi import Depends, HTTPException, status

from .auth import get_current_user, TokenData
from .database import SessionLocalFavorites


def get_db():
    db = SessionLocalFavorites()
    try:
        yield db
    finally:
        db.close()

def get_admin_user(current_user: TokenData = Depends(get_current_user)) -> TokenData:
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized as admin",
        )
    return current_user