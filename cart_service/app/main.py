from fastapi import FastAPI
import uvicorn
from fastapi.openapi.utils import get_openapi

from app.admin import admin
from app.carts.routers import main_router
from app.carts.middleware.guest_cart import CartSessionMiddleware


app = FastAPI(
    title="Cart Service",
)

app.include_router(main_router)
app.add_middleware(CartSessionMiddleware)

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="Cart Service",
        version="1.0.0",
        description="API for Cart Service",
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
    }
    for path in openapi_schema["paths"].values():
        for method in path.values():
            if isinstance(method, dict):
                method["security"] = [{"BearerAuth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi
admin.init_admin(app)

if __name__ == "__main__":
    uvicorn.run("app.main:app")