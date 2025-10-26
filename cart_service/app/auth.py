from typing_extensions import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from pydantic import BaseModel

from app import auth as auth_user
from app import config as app_config


class TokenData(BaseModel):
    user_id: int | None = None
    is_admin: bool = False


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="http://127.0.0.1:8000/users/login/"
)


def get_current_user(
    settings: Annotated[app_config.DataBaseConfig, Depends(app_config.get_db_config)],
    token: str = Depends(oauth2_scheme),
) -> TokenData:
    try:
        payload = jwt.decode(
            token,
            key=settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
        user_id = payload.get("user_id")
        is_admin = payload.get("is_admin", False)
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Неверный токен: отсутствует user_id",
            )
        return TokenData(user_id=user_id, is_admin=is_admin)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный или просроченный токен",
        )


def get_admin_user(
    current_user: TokenData = Depends(auth_user.get_current_user),
) -> TokenData:
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized as admin",
        )
    return current_user
