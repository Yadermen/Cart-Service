#!/bin/bash

echo "Waiting 7 sec..."
sleep 7

echo "Starting Migrations..."
alembic -c /app/alembic/alembic.ini revision --autogenerate -m "cart_alembic_migration"

echo "Starting Upgrade head..."
alembic -c /app/alembic/alembic.ini upgrade head
sleep 2

echo "Starting cart_service FastAPI app..."
uvicorn app.main:app --host 0.0.0.0 --port 80
echo "App started..."

exec "$@"