#!/usr/bin/env python3
"""
Read campus_bites_orders.csv and load it into the orders table in the campus_bites database.
Creates the table if it doesn't exist.
"""
import os
import sys
from pathlib import Path

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "data" / "campus_bites_orders.csv"

DB_CONFIG = {
    "host": os.getenv("PGHOST", "localhost"),
    "port": int(os.getenv("PGPORT", "5432")),
    "dbname": os.getenv("PGDATABASE", "campus_bites"),
    "user": os.getenv("PGUSER", "campusbites"),
    "password": os.getenv("PGPASSWORD", "campusbites"),
}


def main():
    if not CSV_PATH.exists():
        print(f"Error: CSV not found at {CSV_PATH}", file=sys.stderr)
        sys.exit(1)

    df = pd.read_csv(CSV_PATH)

    # Map Yes/No to boolean; NaN becomes None (SQL NULL)
    df["promo_code_used"] = df["promo_code_used"].map({"Yes": True, "No": False})
    df["is_reorder"] = df["is_reorder"].map({"Yes": True, "No": False})
    df["promo_code_used"] = df["promo_code_used"].apply(lambda x: None if pd.isna(x) else x)
    df["is_reorder"] = df["is_reorder"].apply(lambda x: None if pd.isna(x) else x)

    conn = psycopg2.connect(**DB_CONFIG)

    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS orders (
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

        cur.execute("TRUNCATE orders")

        cols = [
            "order_id", "order_date", "order_time", "customer_segment",
            "order_value", "cuisine_type", "delivery_time_mins",
            "promo_code_used", "is_reorder"
        ]
        values = [tuple(row) for row in df[cols].itertuples(index=False)]

        execute_values(
            cur,
            """
            INSERT INTO orders (
                order_id, order_date, order_time, customer_segment,
                order_value, cuisine_type, delivery_time_mins,
                promo_code_used, is_reorder
            ) VALUES %s
            """,
            values,
        )

        cur.execute("SELECT COUNT(*) FROM orders")
        count = cur.fetchone()[0]

    conn.commit()
    conn.close()

    print(f"Loaded {count} rows into orders.")


if __name__ == "__main__":
    main()
