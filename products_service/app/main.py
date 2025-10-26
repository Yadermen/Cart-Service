from app import crud, models, schemas, admin
from app.auth import get_current_user, TokenData
from app.dependencies import get_db
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.openapi.utils import get_openapi
from sqlalchemy.orm import Session

from .database import engine

app = FastAPI(title="Products Service")

models.Base.metadata.create_all(bind=engine)

admin.init_admin(app)

try:
    models.Base.metadata.create_all(bind=engine, checkfirst=True)
except Exception as e:
    print("Ошибка при создании таблиц:", e)

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title="Products Service",
        version="1.0.0",
        description="API for Products Service",
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
    }
    for path in openapi_schema["paths"]:
        for method in openapi_schema["paths"][path]:
            openapi_schema["paths"][path][method]["security"] = [{"BearerAuth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi


@app.post("/products/", response_model=schemas.ProductResponse)
def create_product(
    product: schemas.ProductCreate,
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    return crud.create_product(db=db, product=product, user_id=current_user.user_id)


@app.get("/products/{product_id}", response_model=schemas.ProductResponse)
def read_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    product = crud.get_product(db=db, product_id=product_id, user_id=current_user.user_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.put("/products/{product_id}", response_model=schemas.ProductResponse)
def update_product(
    product_id: int,
    product: schemas.ProductCreate,
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    updated = crud.update_product(db, product_id, product, user_id=current_user.user_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Product not found")
    return updated


@app.delete("/products/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    success = crud.delete_product(db, product_id, user_id=current_user.user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"detail": "Product deleted"}


@app.get("/products/", response_model=list[schemas.ProductResponse])
def list_products(
    skip: int = 0, 
    limit: int = 10, 
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    return crud.get_products(db=db, skip=skip, limit=limit)