from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator, model_validator
import uuid


class AnonymousCartItemCreate(BaseModel):
    product_id: int = Field(..., gt=0, description="ID товара")
    quantity: int = Field(1, gt=0, le=100, description="Количество товара")

    class Config:
        json_schema_extra = {
            "example": {
                "product_id": 123,
                "quantity": 2
            }
        }


class AnonymousCartItemUpdate(BaseModel):
    quantity: int = Field(..., gt=0, le=100, description="Новое количество товара")

    class Config:
        json_schema_extra = {
            "example": {
                "quantity": 3
            }
        }


class CartItemData(BaseModel):
    product_id: int
    quantity: int
    price_at_add: float
    name: Optional[str] = None
    image_url: Optional[str] = None
    current_price: Optional[float] = None

    class Config:
        from_attributes = True


class CartItemResponse(BaseModel):
    product_id: int
    quantity: int
    price_at_add: float
    name: Optional[str] = None
    image_url: Optional[str] = None
    current_price: Optional[float] = None
    line_total: float = 0.0

    @model_validator(mode='before')
    @classmethod
    def calculate_line_total(cls, values):
        price = values.get('price_at_add', 0.0)
        quantity = values.get('quantity', 0)
        values['line_total'] = round(price * quantity, 2)
        return values

    class Config:
        json_schema_extra = {
            "example": {
                "product_id": 123,
                "quantity": 2,
                "price_at_add": 99.99,
                "name": "Товар 123",
                "image_url": "https://example.com/image.jpg",
                "current_price": 99.99,
                "line_total": 199.98
            }
        }


class CartSummaryResponse(BaseModel):
    session_id: str
    items: List[CartItemResponse] = []
    total_items: int = 0
    total_price: float = 0.0
    items_count: int = 0

    @model_validator(mode='before')
    @classmethod
    def calculate_totals(cls, values):
        items = values.get("items", [])
        values["total_items"] = sum(item.get("quantity", 0) for item in items)
        values["total_price"] = round(sum(item.get("line_total", 0.0) for item in items), 2)
        values["items_count"] = len(items)
        return values

    @field_validator('session_id')
    @classmethod
    def validate_session_id(cls, v):
        try:
            uuid.UUID(v)
            return v
        except ValueError:
            raise ValueError('session_id должен быть валидным UUID')

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "123e4567-e89b-12d3-a456-426614174000",
                "items": [
                    {
                        "product_id": 123,
                        "quantity": 2,
                        "price_at_add": 99.99,
                        "name": "Товар 123",
                        "image_url": "https://example.com/image.jpg",
                        "current_price": 99.99,
                        "line_total": 199.98
                    }
                ],
                "total_items": 2,
                "total_price": 199.98,
                "items_count": 1
            }
        }


class CartResponse(BaseModel):
    cart: CartSummaryResponse
    is_anonymous: bool = True

    class Config:
        json_schema_extra = {
            "example": {
                "cart": {
                    "session_id": "123e4567-e89b-12d3-a456-426614174000",
                    "items": [],
                    "total_items": 0,
                    "total_price": 0.0,
                    "items_count": 0
                },
                "is_anonymous": True
            }
        }


class CartOperationResponse(BaseModel):
    detail: str
    cart: Optional[Dict[str, Any]] = None
    success: bool = True

    class Config:
        json_schema_extra = {
            "example": {
                "detail": "Item added to cart",
                "cart": {
                    "session_id": "123e4567-e89b-12d3-a456-426614174000",
                    "items": [],
                    "total_items": 0,
                    "total_price": 0.0,
                    "items_count": 0
                },
                "success": True
            }
        }


class CartInfoResponse(BaseModel):
    session_id: str
    exists: bool
    ttl_seconds: Optional[int] = None
    expires_in_hours: Optional[float] = None

    @field_validator('session_id')
    @classmethod
    def validate_session_id(cls, v):
        try:
            uuid.UUID(v)
            return v
        except ValueError:
            raise ValueError('session_id должен быть валидным UUID')

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "123e4567-e89b-12d3-a456-426614174000",
                "exists": True,
                "ttl_seconds": 604800,
                "expires_in_hours": 168.0
            }
        }


class CartValidationResponse(BaseModel):
    session_id: str
    validation: Dict[str, Any]

    @field_validator('session_id')
    @classmethod
    def validate_session_id(cls, v):
        try:
            uuid.UUID(v)
            return v
        except ValueError:
            raise ValueError('session_id должен быть валидным UUID')

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "123e4567-e89b-12d3-a456-426614174000",
                "validation": {
                    "all_available": True,
                    "unavailable_items": 0,
                    "total_items": 2,
                    "valid_items": 2
                }
            }
        }


class SessionCreateResponse(BaseModel):
    session_id: str
    detail: str

    @field_validator('session_id')
    @classmethod
    def validate_session_id(cls, v):
        try:
            uuid.UUID(v)
            return v
        except ValueError:
            raise ValueError('session_id должен быть валидным UUID')

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "123e4567-e89b-12d3-a456-426614174000",
                "detail": "New cart session created"
            }
        }
