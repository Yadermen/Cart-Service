from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class CartSettingsBase(BaseModel):

    user_id: int = Field(..., description="ID пользователя", gt=0)
    currency_code: str = Field(..., description="Код валюты", min_length=3, max_length=3)


class CartSettingsCreate(CartSettingsBase):

    pass


class CartSettingsUpdate(BaseModel):

    currency_code: Optional[str] = Field(None, description="Код валюты", min_length=3, max_length=3)


class CartSettingsInDBBase(CartSettingsBase):

    id: int = Field(..., description="Уникальный идентификатор")

    model_config = ConfigDict(from_attributes=True)


class CartSettings(CartSettingsInDBBase):
    pass


class CartSettingsInDB(CartSettingsInDBBase):
    pass


class CartSettingsResponse(CartSettingsInDBBase):
    """Схема для ответа API с настройками корзины"""
    pass