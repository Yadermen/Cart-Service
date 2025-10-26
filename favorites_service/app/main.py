from fastapi import FastAPI, Depends, HTTPException
from fastapi.openapi.utils import get_openapi
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from . import models, crud, schemas
from .admin import init_admin
from .auth import get_current_user, TokenData
from .database import engine_favorites
from .dependencies import get_db

app = FastAPI(title="Favorites Service")

models.Base.metadata.create_all(bind=engine_favorites)

init_admin(app)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=app.title,
        version="1.0.0",
        description="",
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
    }
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi


@app.post("/favorites", response_model=schemas.FavoriteItemResponse)
def add_favorite(
    item: schemas.FavoriteItemCreate,
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    if not current_user.user_id:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return crud.add_favorite_item(db, item, current_user.user_id)


@app.get("/favorites", response_model=list[schemas.FavoriteItemResponse])
def list_favorites(
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    if not current_user.user_id:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return crud.get_favorite_items(db, current_user.user_id)


@app.delete("/favorites/{favorite_id}")
def delete_favorite(
    favorite_id: int,
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    if not current_user.user_id:
        raise HTTPException(status_code=401, detail="Unauthorized")
    deleted = crud.delete_favorite_item(db, favorite_id, current_user.user_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"status": "deleted"}
