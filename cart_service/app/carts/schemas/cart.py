from pydantic import BaseModel, Field


class CartItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(default=1, gt=0)
    price_at_add: float = Field(default=0.0, ge=0)



class CartItemUpdate(BaseModel):
    quantity: int = Field(default=1, gt=0)


class CartItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    user_id: int
    price_at_add: float
    currency_id: int
    total_price: float

    class Config:
        from_attributes = True


class CartSummaryResponse(BaseModel):
    total_items: int
    total_price: float


class CartResponse(BaseModel):
    items: list[CartItemResponse]
    summary: CartSummaryResponse







#Hi



