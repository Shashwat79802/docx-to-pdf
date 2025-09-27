#!/bin/bash
set -e

echo "Starting worker..."

# Wait for DB to be ready
until pg_isready -h db -U postgres; do
  echo "Waiting for postgres..."
  sleep 2
done

# Optional: run Alembic migrations if you add them later
# alembic upgrade head

# Start the Celery worker
echo "Starting celery"
exec celery -A app.tasks.celery worker --loglevel=info --concurrency=8
