# Campus Bites Pipeline

Local PostgreSQL database for Campus Bites order data, with CSV data loaded automatically.

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/)
- [Python 3.8+](https://www.python.org/downloads/)
- pip

## Setup

From the project root:

```bash
chmod +x setup.sh
./setup.sh
```

This will:

1. Start PostgreSQL in a Docker container
2. Install Python dependencies
3. Load `data/campus_bites_orders.csv` into the database

## Running SQL Queries

**Option 1: Using psql inside the container**

```bash
docker exec -it campus-bites-db psql -U campusbites -d campus_bites
```

Then run SQL interactively, e.g.:

```sql
SELECT * FROM campus_bites_orders LIMIT 10;
```

**Option 2: One-off query from the command line**

```bash
docker exec campus-bites-db psql -U campusbites -d campus_bites -c "SELECT customer_segment, COUNT(*) FROM campus_bites_orders GROUP BY customer_segment;"
```

**Option 3: Connect from any PostgreSQL client**

- Host: `localhost`
- Port: `5432`
- Database: `campus_bites`
- User: `campusbites`
- Password: `campusbites`

## Database Schema

| Column             | Type        |
|--------------------|-------------|
| order_id           | INTEGER (PK)|
| order_date         | DATE        |
| order_time         | TIME        |
| customer_segment   | VARCHAR     |
| order_value        | DECIMAL     |
| cuisine_type       | VARCHAR     |
| delivery_time_mins | INTEGER     |
| promo_code_used    | BOOLEAN     |
| is_reorder         | BOOLEAN     |

## Reloading Data

To reload the CSV (e.g., after updating the file):

```bash
python scripts/load_data.py
```

## Stopping the Database

```bash
docker compose down
```

To remove the database volume as well:

```bash
docker compose down -v
```
