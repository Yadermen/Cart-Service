#!/bin/bash

until pg_isready -h $DB_HOST -p $DB_PORT -U $POSTGRES_USER; do
  echo "Waiting for database..."
  sleep 2
done

echo "Making migrations..."
python manage.py makemigrations
echo "Running migrations..."
python manage.py migrate

echo "Importing test users..."
python manage.py create_su
python manage.py create_users

echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "Starting gunicorn..."
gunicorn --bind 0.0.0.0:9000 --workers 3 config.wsgi:application
exec "$@"