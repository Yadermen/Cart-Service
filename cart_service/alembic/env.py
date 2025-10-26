import os
import sys
import re
from logging.config import fileConfig

# ВАЖНО: добавляем путь к корневой директории ПЕРЕД импортом app
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Теперь Python знает, где искать модуль app
from app.database import Base
from app.admin.models import CartAdminUser # noqa
from app.carts.models import CartSettings, Currency, CartItem # noqa

from alembic import context
from sqlalchemy import engine_from_config, pool

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

database_url = os.getenv(
    "DATABASE_URL", config.get_main_option("sqlalchemy.url"))
config.set_main_option("sqlalchemy.url", database_url)

def exclude_tables_from_config(config_):
    tables_ = config_.get("tables", None)
    if tables_ is not None:
        tables = tables_.split(",")
    return tables

exclude_tables = re.sub(r"\s+", '',
                        config.get_main_option('exclude', '')).split(',')

def include_object(object, name, type_, *args, **kwargs):
    return not (type_ == 'table' and name in exclude_tables)

def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, literal_binds=True,
                      target_metadata=target_metadata,
                      include_object=include_object)
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.", poolclass=pool.NullPool
    )
    print("Metadata tables:", target_metadata.tables.keys())
    with connectable.connect() as connection:
        context.configure(connection=connection,
                          target_metadata=target_metadata,
                          include_object=include_object)
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()