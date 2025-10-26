from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from sqlalchemy.orm import sessionmaker
from starlette.requests import Request

from .crud import get_admin_user_by_username_pass
from .database import engine_favorites
from .models import AdminUser, FavoriteItem


class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        Session = sessionmaker(autocommit=False,
                               autoflush=False,
                               bind=engine_favorites)
        db = Session()
        form = await request.form()
        username, password = form["username"], form["password"]
        veryfied = get_admin_user_by_username_pass(
            db=db, username=username, plain_password=password)
        db.close()
        if veryfied:
            request.session.update({"token": "..."})
            return True
        return False

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        token = request.session.get("token")

        if not token:
            return False
        return True


class FavoriteItemAdmin(ModelView, model=FavoriteItem):
    pass


class AdminUserAdmin(ModelView, model=AdminUser):
    pass


def init_admin(app):
    authentication_backend = AdminAuth(secret_key="...")
    admin = Admin(app, engine=engine_favorites,
                  authentication_backend=authentication_backend)
    admin.add_view(FavoriteItemAdmin)
    admin.add_view(AdminUserAdmin)
    return admin
