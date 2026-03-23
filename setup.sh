#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "Starting PostgreSQL..."
if docker compose version &> /dev/null; then
  docker compose up -d
elif command -v docker-compose &> /dev/null; then
  docker-compose up -d
else
  echo "Error: Docker and Docker Compose are required. Please install them first." >&2
  exit 1
fi

echo "Waiting for database to be ready..."
sleep 3

echo "Installing Python dependencies..."
pip install -q -r requirements.txt

echo "Loading CSV data..."
python scripts/load_data.py

echo ""
echo "Setup complete. You can run SQL queries with:"
echo "  docker exec -it campus-bites-db psql -U campusbites -d campus_bites"
echo ""
echo "Or connect from a client using:"
echo "  Host: localhost  Port: 5432"
echo "  Database: campus_bites  User: campusbites  Password: campusbites"
