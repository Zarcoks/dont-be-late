#!/bin/bash
set -e

# Wait for database to be ready
echo "Waiting for PostgreSQL..."

while ! python -c "
import os
import psycopg2
try:
    psycopg2.connect(
        dbname=os.environ.get('DATABASE_NAME', 'test_management_db'),
        user=os.environ.get('DATABASE_USERNAME', 'test'),
        password=os.environ.get('DATABASE_PASSWORD', 'test'),
        host=os.environ.get('DATABASE_HOST', 'db'),
        port=os.environ.get('DATABASE_PORT', '5432')
    )
    exit(0)
except Exception:
    exit(1)
" 2>/dev/null; do
    echo "PostgreSQL is unavailable - sleeping..."
    sleep 2
done
echo "PostgreSQL is ready!"


echo "Running database migrations..."
python manage.py migrate --noinput

DJANGO_SUPERUSER_USERNAME=admin \
DJANGO_SUPERUSER_EMAIL=admin@example.com \
DJANGO_SUPERUSER_PASSWORD=projetinfo1A \
python manage.py createsuperuser --noinput || true

echo "Collecting static files..."
python manage.py collectstatic --noinput

# Run the server
gunicorn core.wsgi:application --bind 0.0.0.0:8000 --workers 4 --access-logfile - --error-logfile -

# Execute the main command
exec "$@"
