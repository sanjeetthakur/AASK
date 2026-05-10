"""AI analysis utilities for educational trend insights."""

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from stocks.services import get_stock_snapshot


def analyze_stock_trend(symbol: str) -> dict:
    """Run SMA and linear regression on recent closes for educational insight."""
    snapshot = get_stock_snapshot(symbol, period="3mo")
    closes = [point["close"] for point in snapshot["line_chart"]][-30:]

    if len(closes) < 10:
        raise ValueError("Not enough data to run AI analysis")

    df = pd.DataFrame({"close": closes})
    df["sma_5"] = df["close"].rolling(window=5).mean()
    df["sma_10"] = df["close"].rolling(window=10).mean()

    x = np.arange(len(df)).reshape(-1, 1)
    y = df["close"].values
    model = LinearRegression()
    model.fit(x, y)
    slope = float(model.coef_[0])

    latest_close = float(df["close"].iloc[-1])
    latest_sma_5 = float(df["sma_5"].iloc[-1]) if pd.notna(df["sma_5"].iloc[-1]) else latest_close
    latest_sma_10 = float(df["sma_10"].iloc[-1]) if pd.notna(df["sma_10"].iloc[-1]) else latest_close

    trend = "sideways"
    if slope > 0.05 and latest_sma_5 >= latest_sma_10:
        trend = "upward"
    elif slope < -0.05 and latest_sma_5 <= latest_sma_10:
        trend = "downward"

    message = {
        "upward": "Stock shows upward trend based on last 30 days.",
        "downward": "Stock shows downward trend based on last 30 days.",
        "sideways": "Stock appears range-bound based on last 30 days.",
    }[trend]

    return {
        "symbol": snapshot["symbol"],
        "trend": trend,
        "slope": round(slope, 4),
        "sma_5": round(latest_sma_5, 2),
        "sma_10": round(latest_sma_10, 2),
        "insight": message,
        "disclaimer": "Educational prediction only, not financial advice.",
    }
