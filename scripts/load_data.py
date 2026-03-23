#!/usr/bin/env python3
"""
Load campus_bites_orders.csv into PostgreSQL.
Run this after the database container is up (e.g., via ./setup.sh).
"""
import os
import sys
import time
from pathlib import Path

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

# Project root (parent of scripts/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "data" / "campus_bites_orders.csv"

DB_CONFIG = {
    "host": os.getenv("PGHOST", "localhost"),
    "port": int(os.getenv("PGPORT", "5432")),
    "dbname": os.getenv("PGDATABASE", "campus_bites"),
    "user": os.getenv("PGUSER", "campusbites"),
    "password": os.getenv("PGPASSWORD", "campusbites"),
}


def wait_for_db(max_attempts=30):
    """Wait for PostgreSQL to be ready."""
    for attempt in range(max_attempts):
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            conn.close()
            return True
        except psycopg2.OperationalError:
            if attempt < max_attempts - 1:
                time.sleep(1)
            else:
                raise
    return False


def load_csv():
    if not CSV_PATH.exists():
        print(f"Error: CSV not found at {CSV_PATH}", file=sys.stderr)
        sys.exit(1)

    print("Waiting for PostgreSQL...")
    wait_for_db()

    df = pd.read_csv(CSV_PATH)

    # Map Yes/No to boolean
    df["promo_code_used"] = df["promo_code_used"].map({"Yes": True, "No": False})
    df["is_reorder"] = df["is_reorder"].map({"Yes": True, "No": False})

    conn = psycopg2.connect(**DB_CONFIG)

    with conn.cursor() as cur:
        cur.execute("""
            DROP TABLE IF EXISTS campus_bites_orders;
            CREATE TABLE campus_bites_orders (
                order_id INTEGER PRIMARY KEY,
                order_date DATE NOT NULL,
                order_time TIME NOT NULL,
                customer_segment VARCHAR(50),
                order_value DECIMAL(10, 2),
                cuisine_type VARCHAR(50),
                delivery_time_mins INTEGER,
                promo_code_used BOOLEAN,
                is_reorder BOOLEAN
            );
        """)

        cols = [
            "order_id", "order_date", "order_time", "customer_segment",
            "order_value", "cuisine_type", "delivery_time_mins",
            "promo_code_used", "is_reorder"
        ]
        values = [tuple(row) for row in df[cols].itertuples(index=False)]

        execute_values(
            cur,
            """
            INSERT INTO campus_bites_orders (
                order_id, order_date, order_time, customer_segment,
                order_value, cuisine_type, delivery_time_mins,
                promo_code_used, is_reorder
            ) VALUES %s
            """,
            values,
        )

        cur.execute("SELECT COUNT(*) FROM campus_bites_orders")
        count = cur.fetchone()[0]

    conn.commit()
    conn.close()

    print(f"Loaded {count} rows into campus_bites_orders.")


if __name__ == "__main__":
    load_csv()
