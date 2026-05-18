import requests
import pandas as pd
import os
import time

ALPHA_VANTAGE_KEY = os.getenv("ALPHA_VANTAGE_KEY", "6IRJY29SMY89WEJC")

TICKERS = {
    "AAPL": {"company_name": "Apple Inc.", "sector": "Technology"},
    "MSFT": {"company_name": "Microsoft Corporation", "sector": "Technology"},
    "GOOGL": {"company_name": "Alphabet Inc.", "sector": "Technology"},
    "JPM":  {"company_name": "JPMorgan Chase & Co.", "sector": "Finance"},
    "TSLA": {"company_name": "Tesla Inc.", "sector": "Automotive"},
}

def extract_stock_metadata() -> dict:
    return TICKERS

def extract_daily_prices(ticker: str, period: str = "90d") -> pd.DataFrame:
    """
    Fetch daily OHLCV data from Alpha Vantage.
    outputsize: 'compact' = last 100 days, 'full' = 20 years
    """
    outputsize = "full" if period == "90d" else "compact"
    print(f"[EXTRACT] Fetching {ticker} from Alpha Vantage (outputsize={outputsize})")

    url = (
        f"https://www.alphavantage.co/query"
        f"?function=TIME_SERIES_DAILY"
        f"&symbol={ticker}"
        f"&outputsize={outputsize}"
        f"&apikey={ALPHA_VANTAGE_KEY}"
    )

    response = requests.get(url, timeout=30)
    data = response.json()

    if "Time Series (Daily)" not in data:
        print(f"[EXTRACT] WARNING: No data for {ticker}. Response: {data}")
        return pd.DataFrame()

    ts = data["Time Series (Daily)"]
    rows = []
    for date_str, values in ts.items():
        rows.append({
            "ticker": ticker,
            "date": date_str,
            "open_price": float(values["1. open"]),
            "high_price": float(values["2. high"]),
            "low_price": float(values["3. low"]),
            "close_price": float(values["4. close"]),
            "volume": float(values["5. volume"]),
        })

    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df = df.sort_values("date").reset_index(drop=True)

    # Filter to last 90 days if compact
    if period != "90d":
        cutoff = pd.Timestamp.today().date() - pd.Timedelta(days=7)
        df = df[df["date"] >= cutoff]

    print(f"[EXTRACT] Got {len(df)} rows for {ticker}")
    return df