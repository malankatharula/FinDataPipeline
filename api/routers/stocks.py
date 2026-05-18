from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from database import get_db
from models import Stock, DailyPrice
import math

router = APIRouter()

def clean_float(val):
    """Convert NaN/Inf to None for JSON compliance."""
    if val is None:
        return None
    if isinstance(val, float) and (math.isnan(val) or math.isinf(val)):
        return None
    return val

def clean_price(p):
    return {
        "id": p.id,
        "ticker": p.ticker,
        "date": str(p.date),
        "open_price": clean_float(p.open_price),
        "high_price": clean_float(p.high_price),
        "low_price": clean_float(p.low_price),
        "close_price": clean_float(p.close_price),
        "volume": clean_float(p.volume),
        "pct_change": clean_float(p.pct_change),
        "moving_avg_7": clean_float(p.moving_avg_7),
        "moving_avg_30": clean_float(p.moving_avg_30),
    }

@router.get("/")
def get_all_stocks(db: Session = Depends(get_db)):
    return db.query(Stock).all()

@router.get("/{ticker}/latest")
def get_latest_price(ticker: str, db: Session = Depends(get_db)):
    price = (
        db.query(DailyPrice)
        .filter(DailyPrice.ticker == ticker.upper())
        .order_by(desc(DailyPrice.date))
        .first()
    )
    if not price:
        raise HTTPException(status_code=404, detail=f"No data found for {ticker}")
    return clean_price(price)

@router.get("/{ticker}/history")
def get_price_history(ticker: str, limit: int = 30, db: Session = Depends(get_db)):
    prices = (
        db.query(DailyPrice)
        .filter(DailyPrice.ticker == ticker.upper())
        .order_by(desc(DailyPrice.date))
        .limit(limit)
        .all()
    )
    if not prices:
        raise HTTPException(status_code=404, detail=f"No data found for {ticker}")
    return [clean_price(p) for p in prices]

@router.get("/{ticker}/summary")
def get_summary(ticker: str, db: Session = Depends(get_db)):
    prices = (
        db.query(DailyPrice)
        .filter(DailyPrice.ticker == ticker.upper())
        .order_by(desc(DailyPrice.date))
        .limit(30)
        .all()
    )
    if not prices:
        raise HTTPException(status_code=404, detail=f"No data found for {ticker}")

    closes = [p.close_price for p in prices if p.close_price]
    return {
        "ticker": ticker.upper(),
        "latest_close": closes[0] if closes else None,
        "30d_high": max(closes) if closes else None,
        "30d_low": min(closes) if closes else None,
        "data_points": len(prices)
    }