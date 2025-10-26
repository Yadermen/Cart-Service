import os

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not set or is empty.")

engine_favorites = create_engine(DATABASE_URL)
SessionLocalFavorites = sessionmaker(autocommit=False, autoflush=False, bind=engine_favorites)

Base = declarative_base()