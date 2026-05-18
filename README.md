# FinDataPipeline

An automated financial data ETL pipeline that fetches real stock market data daily, transforms it, stores it in PostgreSQL, and serves it through a live dashboard.

![Dashboard Preview](assets/dashboard.png)

## What It Does

- **Extracts** daily OHLCV stock data for AAPL, MSFT, GOOGL, JPM, TSLA from Alpha Vantage API
- **Transforms** raw data — computes daily % change, 7-day and 30-day moving averages
- **Loads** processed data into PostgreSQL
- **Orchestrates** the pipeline with Apache Airflow — runs automatically every weekday at 6pm UTC
- **Serves** processed data via a FastAPI REST API
- **Visualizes** live price charts and stats on a dark-themed dashboard

## Tech Stack

| Layer | Technology |
|---|---|
| Orchestration | Apache Airflow 2.9 |
| Database | PostgreSQL 16 |
| API | FastAPI + SQLAlchemy |
| ETL | Python (requests, pandas, psycopg2) |
| Data Source | Alpha Vantage API (free tier) |
| Dashboard | HTML + CSS + Chart.js |
| Infrastructure | Docker Compose |

## Architecture
Alpha Vantage API
↓ Extract (etl/extract.py)
Raw OHLCV Data
↓ Transform (etl/transform.py)
Cleaned Data + Moving Averages + % Change
↓ Load (etl/load.py)
PostgreSQL (finance_db)
↓ Serve (api/)
FastAPI REST Endpoints
↓ Visualize (dashboard/)
Live Market Dashboard
↑ Schedule
Apache Airflow DAG (weekdays 18:00 UTC)

## Project Structure
FinDataPipeline/
├── docker-compose.yml
├── .env
├── init-db.sql
├── airflow/
│   ├── dags/
│   │   └── financial_etl_dag.py
│   └── requirements.txt
├── etl/
│   ├── extract.py
│   ├── transform.py
│   └── load.py
├── api/
│   ├── main.py
│   ├── models.py
│   ├── database.py
│   ├── routers/
│   │   └── stocks.py
│   ├── requirements.txt
│   └── Dockerfile
└── dashboard/
├── index.html
├── css/style.css
└── js/main.js

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/stocks/` | List all tracked stocks |
| GET | `/stocks/{ticker}/latest` | Latest price data for a ticker |
| GET | `/stocks/{ticker}/history` | Price history (default 30 days) |
| GET | `/stocks/{ticker}/summary` | 30-day high/low/close summary |
| GET | `/health` | API health check |

## Running Locally

**Prerequisites:** Docker Desktop

```bash
git clone https://github.com/malankatharula/FinDataPipeline.git
cd FinDataPipeline
```

Create `.env` file:
```env
POSTGRES_USER=malanka
POSTGRES_PASSWORD=findata123
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
AIRFLOW_DB=airflow_db
FINANCE_DB=finance_db
AIRFLOW__CORE__EXECUTOR=LocalExecutor
AIRFLOW__CORE__LOAD_EXAMPLES=False
AIRFLOW__WEBSERVER__SECRET_KEY=supersecretkey123
AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql+psycopg2://malanka:findata123@postgres:5432/airflow_db
DATABASE_URL=postgresql+psycopg2://malanka:findata123@postgres:5432/finance_db
ALPHA_VANTAGE_KEY=your_api_key_here
```

Get a free Alpha Vantage API key at [alphavantage.co](https://www.alphavantage.co/support/#api-key)

```bash
docker compose up --build -d
```

- **Dashboard:** http://localhost:8000
- **API docs:** http://localhost:8000/docs
- **Airflow:** http://localhost:8080 (admin/admin)

Trigger the DAG manually in Airflow to load initial data.

## Airflow DAG

The `financial_etl_pipeline` DAG runs sequentially:
ensure_tables → load_metadata → etl_AAPL → etl_MSFT → etl_GOOGL → etl_JPM → etl_TSLA

Schedule: `0 18 * * 1-5` (weekdays at 6pm UTC, after US market close)

## Author

**Malanka Tharula** — [GitHub](https://github.com/malankatharula) · [LinkedIn](https://linkedin.com/in/malanka-tharula-b329432a7)