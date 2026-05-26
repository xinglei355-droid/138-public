set -e

echo "Checking PostgreSQL cluster..."
if [ ! -d "/var/lib/postgresql/15/main" ]; then
    echo "Creating PostgreSQL cluster..."
    pg_createcluster 15 main --start
fi

echo "Starting PostgreSQL..."
pg_ctlcluster 15 main start 2>/dev/null || true

echo "Waiting for PostgreSQL to be ready..."
for i in {1..30}; do
    if su - postgres -c "psql -c 'SELECT 1'" > /dev/null 2>&1; then
        break
    fi
    echo "PostgreSQL not ready yet... waiting ($i/30)"
    sleep 1
done

echo "Configuring PostgreSQL user and database..."
su - postgres -c "psql -c \"CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';\"" 2>/dev/null || true
su - postgres -c "psql -c \"ALTER USER $DB_USER WITH SUPERUSER;\""
su - postgres -c "psql -c \"CREATE DATABASE $DB_NAME OWNER $DB_USER;\"" 2>/dev/null || true
su - postgres -c "psql -c \"CREATE DATABASE ${DB_NAME}_test OWNER $DB_USER;\"" 2>/dev/null || true

echo "Running database migrations..."
cd /app
alembic upgrade head

echo "Seeding initial data..."
python3 -m app.seed

echo "Starting application..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
