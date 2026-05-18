import sys

# Force fresh import every time — no stale cache
for mod in list(sys.modules.keys()):
    if mod in ("extract", "transform", "load"):
        del sys.modules[mod]

from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

# Make etl/ importable inside Airflow container
sys.path.insert(0, "/opt/airflow/etl")

from extract import extract_stock_metadata, extract_daily_prices, TICKERS
from transform import transform_prices
from load import ensure_tables_exist, load_stock_metadata, load_daily_prices

# ── DAG default args ──────────────────────────────────────────────
default_args = {
    "owner": "malanka",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "email_on_failure": False,
}

# ── Task functions ────────────────────────────────────────────────

def task_ensure_tables():
    ensure_tables_exist()

def task_load_metadata():
    tickers = extract_stock_metadata()
    load_stock_metadata(tickers)

def task_etl_ticker(ticker: str, is_first_run: bool = False):
    import time
    period = "90d" if is_first_run else "7d"
    raw_df = extract_daily_prices(ticker, period=period)
    transformed_df = transform_prices(raw_df)
    load_daily_prices(transformed_df)
    time.sleep(15)

# ── DAG definition ────────────────────────────────────────────────

with DAG(
    dag_id="financial_etl_pipeline",
    description="Fetch, transform and load daily stock prices into PostgreSQL",
    default_args=default_args,
    start_date=datetime(2024, 1, 1),
    schedule_interval="0 18 * * 1-5",
    catchup=False,
    tags=["finance", "etl"],
) as dag:

    t_ensure_tables = PythonOperator(
        task_id="ensure_tables",
        python_callable=task_ensure_tables,
    )

    t_load_metadata = PythonOperator(
        task_id="load_stock_metadata",
        python_callable=task_load_metadata,
    )

    # One task per ticker — runs sequentially to respect rate limits
    etl_tasks = []
    for ticker in TICKERS:
        t = PythonOperator(
            task_id=f"etl_{ticker}",
            python_callable=task_etl_ticker,
            op_kwargs={"ticker": ticker, "is_first_run": False},
        )
        etl_tasks.append(t)

    # ── Dependencies ──────────────────────────────────────────────
    # ensure_tables → load_metadata → AAPL → MSFT → GOOGL → JPM → TSLA
    t_ensure_tables >> t_load_metadata
    for i in range(len(etl_tasks)):
        if i == 0:
            t_load_metadata >> etl_tasks[0]
        else:
            etl_tasks[i-1] >> etl_tasks[i]