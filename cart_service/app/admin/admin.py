from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request


from app.admin import service as admin_service
from app import database as db_config
from app.admin import models as admin_model
from app.carts import models as cart_model


class AdminAuth(AuthenticationBackend):

    async def login(self, request: Request) -> bool:
        form = await request.form()
        username = str(form.get("username"))
        password = str(form.get("password"))

        with db_config.sync_sessionmaker() as session:
            db = admin_service.AdminCRUD(session)
            verified = db.get_admin_user_by_username_pass(
                username=username, plain_password=password
            )
            if verified:
                request.session.update({"token": "..."})  # Session token.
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


class CartItemAdmin(ModelView, model=cart_model.CartItem):
    column_list = [
        cart_model.CartItem.id,
        cart_model.CartItem.product_id,
        cart_model.CartItem.user_id,
        cart_model.CartItem.price_at_add,
        cart_model.CartItem.quantity,
    ]


class AdminUserAdmin(ModelView, model=admin_model.CartAdminUser):
    column_list = [
        admin_model.CartAdminUser.id,
        admin_model.CartAdminUser.username,
        admin_model.CartAdminUser.hashed_password,
    ]


def init_admin(app):
    authentication_backend = AdminAuth(secret_key="...")
    admin = Admin(
        app,
        engine=db_config.sync_engine,
        authentication_backend=authentication_backend,
    )
    admin.add_view(CartItemAdmin)
    admin.add_view(AdminUserAdmin)
    return admin
