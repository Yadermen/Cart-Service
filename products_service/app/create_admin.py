from app import models, crud
from app.database import engine_favorites
from passlib.context import CryptContext
from sqlalchemy.orm import sessionmaker

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

models.Base.metadata.create_all(bind=engine_favorites)

SessionLocalFavorites = sessionmaker(autocommit=False, autoflush=False, bind=engine_favorites)
db = SessionLocalFavorites()

username = "admin"
password = "adminpassword"

admin_user = crud.get_admin_user_by_username(db, username=username)
if not admin_user:
    admin_user = crud.create_admin_user(db, username=username, password=password)
    print(f"Admin user created: {username}")
else:
    print(f"Admin user {username} already exists.")

db.close()
