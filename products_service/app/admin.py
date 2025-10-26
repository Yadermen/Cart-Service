
from fastapi_storages import FileSystemStorage
from fastapi_storages.integrations.sqlalchemy import FileType
from sqladmin import Admin, ModelView
from sqlalchemy.orm import declarative_base

from .database import engine
from .models import Category, SubCategory, Product, AdminUser

Base = declarative_base()
storage = FileSystemStorage(path="/tmp")

class CategoryAdmin(ModelView, model=Category):
    column_list = [Category.id, Category.name, Category.slug, Category.image]
    column_formatters = {
         "id": lambda m, prop: f"{m.id} - {m.name}"
    }

class SubCategoryAdmin(ModelView, model=SubCategory):
    form_excluded_columns = ["products"]
    column_list = [SubCategory.id, SubCategory.name, SubCategory.slug, SubCategory.image, SubCategory.category]
    column_formatters = {
         "id": lambda m, prop: f"{m.id} - {m.name}",
         "category": lambda m, prop: m.category.name if m.category else ""
    }

class ProductAdmin(ModelView, model=Product):
    column_list = [Product.id, Product.name, Product.slug, Product.price, Product.subcategory]
    column_formatters = {
         "id": lambda m, prop: f"{m.id} - {m.name}",
         "subcategory": lambda m, prop: m.subcategory.name if m.subcategory else ""
    }

class AdminUserAdmin(ModelView, model=AdminUser):
    column_list = [AdminUser.id, AdminUser.username]
    column_formatters = {
         "id": lambda m, prop: f"{m.id} - {m.username}"
    }

def init_admin(app):
    admin = Admin(app, engine=engine)
    admin.add_view(CategoryAdmin)
    admin.add_view(SubCategoryAdmin)
    admin.add_view(ProductAdmin)
    admin.add_view(AdminUserAdmin)
    return admin