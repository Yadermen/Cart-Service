from typing import List, Optional

from pydantic import BaseModel


class SubCategoryBase(BaseModel):
    name: str
    slug: str
    image: Optional[str] = None


class SubCategoryResponse(SubCategoryBase):
    id: int

    class Config:
        from_attributes = True


class CategoryBase(BaseModel):
    name: str
    slug: str
    image: Optional[str] = None


class CategoryCreate(CategoryBase):
    pass


class CategoryResponse(CategoryBase):
    id: int
    subcategories: List[SubCategoryResponse] = []

    class Config:
        from_attributes = True


class ProductBase(BaseModel):
    name: str
    slug: str
    price: float


class ProductCreate(ProductBase):
    subcategory_id: int
    image_small: Optional[str] = None
    image_medium: Optional[str] = None
    image_large: Optional[str] = None


class ProductResponse(ProductBase):
    id: int
    subcategory: SubCategoryResponse
    images: List[Optional[str]] = []

    class Config:
        from_attributes = True
