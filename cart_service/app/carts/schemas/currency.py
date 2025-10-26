from typing import Optional
from pydantic import BaseModel, Field


class CurrencyBase(BaseModel):
    code: str = Field(..., min_length=3, max_length=3)
    symbol: str = Field(..., min_length=1, max_length=5)
    is_active: bool = Field(default=True)


class CurrencyCreate(CurrencyBase):
    is_default: bool = Field(default=False)


class CurrencyUpdate(BaseModel):
    symbol: Optional[str] = Field(None, min_length=1, max_length=5)
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None


class CurrencyResponse(CurrencyBase):
    id: int
    is_default: bool

    class Config:
        from_attributes = True