from fastapi_storages import FileSystemStorage
from fastapi_storages.integrations.sqlalchemy import FileType
from sqlalchemy import (Column, Integer, String, Float,
                        ForeignKey, CheckConstraint)
from sqlalchemy.orm import relationship, validates

from .database import Base

storage = FileSystemStorage(path="/tmp")


class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    slug = Column(String, unique=True, index=True, nullable=False)
    image = Column(FileType(storage=storage))
    subcategories = relationship(
        "SubCategory", back_populates="category", cascade="all, delete")

    def __str__(self):
        return self.name


class SubCategory(Base):
    __tablename__ = "subcategories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    slug = Column(String, unique=True, index=True, nullable=False)
    image = Column(FileType(storage=storage))
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    category = relationship("Category", back_populates="subcategories")
    products = relationship(
        "Product", back_populates="subcategory", cascade="all, delete")

    def __str__(self):
        return self.name


class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    slug = Column(String, unique=True, index=True, nullable=False)
    image_small = Column(FileType(storage=storage), nullable=True)
    image_medium = Column(FileType(storage=storage), nullable=True)
    image_large = Column(FileType(storage=storage), nullable=True)
    price = Column(Float, nullable=False)
    subcategory_id = Column(Integer, ForeignKey(
        "subcategories.id"), nullable=False)
    subcategory = relationship("SubCategory", back_populates="products")
    stock = Column(Integer, nullable=False, default=0)

    __table_args__ = (
        CheckConstraint("price >= 0", name="price_non_negative"),
    )

    @validates('price')
    def validate_price(self, key, price):
        if price < 0:
            raise ValueError("Price must be non-negative")
        return price

    def __str__(self):
        return f"{self.id} - {self.name}"


class AdminUser(Base):
    __tablename__ = "admin_users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
