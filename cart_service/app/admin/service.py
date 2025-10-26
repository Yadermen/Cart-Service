from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.admin import models as admin_model
from app.admin import utils as admin_utility


class AdminCRUD:
    def __init__(self, db: Session):
        self.db = db

    def get_admin_user_by_username(
        self, username: str
    ) -> admin_model.CartAdminUser | None:
        try:
            stmt = select(admin_model.CartAdminUser).filter_by(
                username=username
            )
            result = self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError as e:
            self.db.rollback()
            raise e

    def create_admin_user(self, username: str, password: str):
        hashed_password = admin_utility.pwd_context.hash(password)
        try:
            admin_user = admin_model.CartAdminUser(
                username=username, hashed_password=hashed_password
            )
            self.db.add(admin_user)
            self.db.commit()
            self.db.refresh(admin_user)
            return admin_user
        except SQLAlchemyError as e:
            self.db.rollback()
            raise e

    def get_admin_user_by_username_pass(
        self, username: str, plain_password: str
    ) -> bool | None:
        user = self.get_admin_user_by_username(username=username)
        if user:
            return admin_utility.verify_password(
                plain_password, user.hashed_password
            )
        return None
