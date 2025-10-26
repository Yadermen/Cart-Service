from app.admin import service as admin_service
from app import database as db_config

username = "admin"
password = "adminpassword"


def create_admin():
    with db_config.sync_sessionmaker() as session:
        db = admin_service.AdminCRUD(session)
        admin_user = db.get_admin_user_by_username(username=username)
        if not admin_user:
            admin_user = db.create_admin_user(
                username=username, password=password
            )
            print(f"Admin user created: {username}")
        else:
            print(f"Admin user {username} already exists.")


create_admin()
