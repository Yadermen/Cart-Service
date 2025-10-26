from passlib.context import CryptContext
from sqlalchemy.orm import Session

from . import models, schemas

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_category(db: Session, category: schemas.CategoryCreate):
    db_category = models.Category(**category.model_dump())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category


def get_categories(db: Session, skip: int = 0, limit: int = 10):
    return db.query(models.Category).offset(skip).limit(limit).all()


def create_subcategory(db: Session, subcategory: schemas.SubCategoryBase, category_id: int):
    db_subcategory = models.SubCategory(**subcategory.model_dump(), category_id=category_id)
    db.add(db_subcategory)
    db.commit()
    db.refresh(db_subcategory)
    return db_subcategory


def create_product(db: Session, product: schemas.ProductCreate):
    db_product = models.Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


def get_products(db: Session, skip: int = 0, limit: int = 10):
    return db.query(models.Product).offset(skip).limit(limit).all()


def get_product(db: Session, product_id: int, user_id: int):
    return db.query(models.Product).filter(models.Product.id == product_id).first()


def update_product(db: Session, product_id: int, data: schemas.ProductCreate, user_id: int):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        return None
    for key, value in data.model_dump().items():
        setattr(product, key, value)
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: int, user_id: int):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        return False
    db.delete(product)
    db.commit()
    return True


def create_admin_user(db: Session, username: str, password: str):
    hashed_password = pwd_context.hash(password)
    admin_user = models.AdminUser(username=username, hashed_password=hashed_password)
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)
    return admin_user


def get_admin_user_by_username(db: Session, username: str):
    return db.query(models.AdminUser).filter(models.AdminUser.username == username).first()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)