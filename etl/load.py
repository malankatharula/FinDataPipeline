import os
import psycopg2
from psycopg2.extras import execute_values

DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": os.getenv("POSTGRES_PORT", 5432),
    "dbname": os.getenv("FINANCE_DB", "finance_db"),
    "user": os.getenv("POSTGRES_USER", "malanka"),
    "password": os.getenv("POSTGRES_PASSWORD", "findata123"),
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def ensure_tables_exist():
    """Create tables if they don't exist yet."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS stocks (
            id SERIAL PRIMARY KEY,
            ticker VARCHAR(10) UNIQUE NOT NULL,
            company_name VARCHAR(100) NOT NULL,
            sector VARCHAR(50),
            created_at TIMESTAMP DEFAULT NOW()
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS daily_prices (
            id SERIAL PRIMARY KEY,
            ticker VARCHAR(10) NOT NULL,
            date DATE NOT NULL,
            open_price FLOAT,
            high_price FLOAT,
            low_price FLOAT,
            close_price FLOAT,
            volume FLOAT,
            pct_change FLOAT,
            moving_avg_7 FLOAT,
            moving_avg_30 FLOAT,
            UNIQUE(ticker, date)
        );
    """)

    conn.commit()
    cur.close()
    conn.close()
    print("[LOAD] Tables verified.")

def load_stock_metadata(tickers: dict):
    """Upsert stock metadata rows."""
    conn = get_connection()
    cur = conn.cursor()

    rows = [
        (ticker, meta["company_name"], meta["sector"])
        for ticker, meta in tickers.items()
    ]

    execute_values(cur, """
        INSERT INTO stocks (ticker, company_name, sector)
        VALUES %s
        ON CONFLICT (ticker) DO UPDATE
            SET company_name = EXCLUDED.company_name,
                sector = EXCLUDED.sector;
    """, rows)

    conn.commit()
    cur.close()
    conn.close()
    print(f"[LOAD] Upserted {len(rows)} stock metadata rows.")

def load_daily_prices(df):
    """Upsert daily price rows. Skips duplicates on (ticker, date)."""
    if df.empty:
        print("[LOAD] Empty dataframe, skipping.")
        return

    conn = get_connection()
    cur = conn.cursor()

    rows = [
        (
            row["ticker"],
            row["date"],
            row["open_price"],
            row["high_price"],
            row["low_price"],
            row["close_price"],
            row["volume"],
            row.get("pct_change"),
            row.get("moving_avg_7"),
            row.get("moving_avg_30"),
        )
        for _, row in df.iterrows()
    ]

    execute_values(cur, """
        INSERT INTO daily_prices
            (ticker, date, open_price, high_price, low_price,
             close_price, volume, pct_change, moving_avg_7, moving_avg_30)
        VALUES %s
        ON CONFLICT (ticker, date) DO UPDATE
            SET close_price   = EXCLUDED.close_price,
                pct_change    = EXCLUDED.pct_change,
                moving_avg_7  = EXCLUDED.moving_avg_7,
                moving_avg_30 = EXCLUDED.moving_avg_30;
    """, rows)

    conn.commit()
    cur.close()
    conn.close()
    print(f"[LOAD] Upserted {len(rows)} price rows for {df['ticker'].iloc[0]}.")