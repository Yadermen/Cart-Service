from passlib.context import CryptContext
from sqlalchemy.orm import Session

from . import models, schemas

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_favorite_items(db: Session, user_id: int):
    return db.query(models.FavoriteItem).filter(models.FavoriteItem.user_id == user_id).all()


def add_favorite_item(db: Session, item: schemas.FavoriteItemCreate, user_id: int):
    db_item = models.FavoriteItem(**item.dict(), user_id=user_id)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


def delete_favorite_item(db: Session, item_id: int, user_id: int):
    fav = db.query(models.FavoriteItem).filter(
        models.FavoriteItem.id == item_id,
        models.FavoriteItem.user_id == user_id
    ).first()
    if fav:
        db.delete(fav)
        db.commit()
    return fav


def create_admin_user(db: Session, username: str, password: str):
    hashed_password = pwd_context.hash(password)
    admin_user = models.AdminUser(
        username=username, hashed_password=hashed_password)
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)
    return admin_user


def get_admin_user_by_username(db: Session, username: str):
    return db.query(models.AdminUser).filter(
        models.AdminUser.username == username).first()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_admin_user_by_username_pass(db: Session, username: str,
                                    plain_password: str) -> bool:
    user = get_admin_user_by_username(db=db, username=username)
    return verify_password(plain_password, user.hashed_password)
