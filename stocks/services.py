"""Service helpers for fetching and shaping stock data."""

from decimal import Decimal
import logging
import os
import time

from django.core.cache import cache
import pandas as pd
import yfinance as yf


CACHE_TTL_SECONDS = 60
RETRY_COUNT = 2

logger = logging.getLogger(__name__)


def _normalize_symbol(symbol: str) -> str:
    return symbol.strip().upper().replace(" ", "")


def _build_symbol_candidates(symbol: str) -> list[str]:
    """Generate likely exchange candidates for a user-entered symbol."""
    normalized = _normalize_symbol(symbol)
    if not normalized:
        return []

    if "." in normalized:
        return [normalized]

    if normalized.endswith("NS") or normalized.endswith("BO"):
        base = normalized[:-2]
        suffix = normalized[-2:]
        preferred = f"{base}.{suffix}"
        # Try both forms to support user input like INFYNS.
        return [preferred, normalized]

    default_exchange = os.getenv("STOCK_DEFAULT_EXCHANGE", "NS").upper()
    if default_exchange == "GLOBAL":
        return [normalized, f"{normalized}.NS", f"{normalized}.BO"]

    # Default to Indian market preference for this platform.
    return [f"{normalized}.NS", f"{normalized}.BO", normalized]


def _fetch_history(candidate_symbol: str, period: str) -> pd.DataFrame:
    """Fetch historical bars with small retry budget for transient API/network issues."""
    last_error = None

    for attempt in range(RETRY_COUNT + 1):
        try:
            history = yf.download(
                candidate_symbol,
                period=period,
                interval="1d",
                progress=False,
                threads=False,
                auto_adjust=False,
            )
            if history is not None and not history.empty:
                return history
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            logger.warning("Stock history fetch failed for %s: %s", candidate_symbol, exc)

        if attempt < RETRY_COUNT:
            time.sleep(0.4)

    if last_error:
        logger.warning("Final retry failed for %s: %s", candidate_symbol, last_error)
    return pd.DataFrame()


def _normalize_history_frame(history: pd.DataFrame) -> pd.DataFrame:
    """Return frame with standard OHLC columns, handling yfinance MultiIndex outputs."""
    if history is None or history.empty:
        return pd.DataFrame()

    frame = history.copy()
    if isinstance(frame.columns, pd.MultiIndex):
        frame.columns = [str(col[0]) for col in frame.columns]

    required = ["Open", "High", "Low", "Close"]
    if not all(col in frame.columns for col in required):
        return pd.DataFrame()

    return frame


def get_stock_snapshot(symbol: str, period: str = "3mo") -> dict:
    """Fetch latest and historical data for a symbol in chart-ready format."""
    normalized_symbol = _normalize_symbol(symbol)
    cache_key = f"stock_snapshot:{normalized_symbol}:{period}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    history = pd.DataFrame()
    selected_symbol = normalized_symbol

    for candidate in _build_symbol_candidates(normalized_symbol):
        bars = _fetch_history(candidate, period=period)
        if bars.empty:
            # Secondary period fallback can rescue symbols with sparse availability.
            bars = _fetch_history(candidate, period="6mo")
        normalized = _normalize_history_frame(bars)
        if not normalized.empty:
            history = normalized
            selected_symbol = candidate
            break

    if history.empty:
        raise ValueError(
            "Unable to fetch stock data right now. Try a valid symbol like TCS, INFY, RELIANCE, or AAPL."
        )

    history = history.tail(90)
    history = history.dropna(subset=["Open", "High", "Low", "Close"])
    if history.empty:
        raise ValueError("Stock data is incomplete for this symbol. Please try another one.")

    latest_close = Decimal(str(round(float(history["Close"].iloc[-1]), 2)))

    line_chart = [
        {
            "date": idx.strftime("%Y-%m-%d"),
            "close": round(float(row["Close"]), 2),
        }
        for idx, row in history.tail(90).iterrows()
    ]

    candlestick = [
        {
            "x": idx.strftime("%Y-%m-%d"),
            "o": round(float(row["Open"]), 2),
            "h": round(float(row["High"]), 2),
            "l": round(float(row["Low"]), 2),
            "c": round(float(row["Close"]), 2),
        }
        for idx, row in history.tail(90).iterrows()
    ]

    payload = {
        "symbol": selected_symbol,
        "current_price": latest_close,
        "currency": "INR",
        "line_chart": line_chart,
        "candlestick": candlestick,
    }
    cache.set(cache_key, payload, CACHE_TTL_SECONDS)
    return payload


def get_current_price(symbol: str) -> Decimal:
    """Return current close price from snapshot service."""
    snapshot = get_stock_snapshot(symbol, period="1mo")
    return Decimal(str(snapshot["current_price"]))
