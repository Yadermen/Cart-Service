from pydantic import BaseModel


class FavoriteItemBase(BaseModel):
    product_id: int


class FavoriteItemCreate(FavoriteItemBase):
    pass


class FavoriteItemResponse(BaseModel):
    id: int
    product_id: int
    user_id: int

    class Config:
        from_attributes = True


class TokenData(BaseModel):
    user_id: int | None = None
    is_admin: bool = False
