import pandas as pd

def transform_prices(df: pd.DataFrame) -> pd.DataFrame:
    """
    Takes raw OHLCV dataframe and computes:
    - Daily % change
    - 7-day moving average of close
    - 30-day moving average of close
    """
    if df.empty:
        return df

    print(f"[TRANSFORM] Processing {df['ticker'].iloc[0]} — {len(df)} rows")

    df = df.sort_values("date").reset_index(drop=True)

    # Daily percentage change
    df["pct_change"] = df["close_price"].pct_change() * 100
    df["pct_change"] = df["pct_change"].round(4)

    # Moving averages
    df["moving_avg_7"] = (
        df["close_price"].rolling(window=7, min_periods=1).mean().round(4)
    )
    df["moving_avg_30"] = (
        df["close_price"].rolling(window=30, min_periods=1).mean().round(4)
    )

    # Round prices
    for col in ["open_price", "high_price", "low_price", "close_price"]:
        df[col] = df[col].round(4)

    # Drop rows where close is null
    df = df.dropna(subset=["close_price"])

    return df