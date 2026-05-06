#!/bin/bash

set -e

echo "Initializing PostgreSQL data directory if needed..."
if [ ! -d "/var/lib/postgresql/data/base" ]; then
    mkdir -p /var/lib/postgresql/data
    chown -R postgres:postgres /var/lib/postgresql
    su - postgres -c "/usr/lib/postgresql/15/bin/initdb -D /var/lib/postgresql/data" || true
fi

echo "Starting PostgreSQL..."
su - postgres -c "/usr/lib/postgresql/15/bin/pg_ctl -D /var/lib/postgresql/data -l /var/log/postgresql/postgresql.log -o '-p 5432' start"

echo "Waiting for PostgreSQL to be ready..."
for i in {1..30}; do
    if su - postgres -c "pg_isready"; then
        break
    fi
    echo "PostgreSQL is not ready yet... waiting $i/30"
    sleep 1
done

echo "PostgreSQL is ready!"

echo "Creating database user and database..."
su - postgres -c "psql -c \"SELECT 1 FROM pg_roles WHERE rolname='mdm_user';\"" | grep -q 1 || \
    su - postgres -c "psql -c \"CREATE USER mdm_user WITH PASSWORD 'mdm_password' CREATEDB;\""

su - postgres -c "psql -c \"SELECT 1 FROM pg_database WHERE datname='mdm_db';\"" | grep -q 1 || \
    su - postgres -c "psql -c \"CREATE DATABASE mdm_db OWNER mdm_user;\""

echo "Grant privileges..."
su - postgres -c "psql -c \"GRANT ALL PRIVILEGES ON DATABASE mdm_db TO mdm_user;\""
su - postgres -c "psql -d mdm_db -c \"GRANT ALL ON SCHEMA public TO mdm_user;\""

echo "Running database migrations..."
cd /app
python manage.py migrate --noinput

echo "Seeding initial data..."
python manage.py seed_data

echo "Starting Django development server..."
python manage.py runserver 0.0.0.0:8000
