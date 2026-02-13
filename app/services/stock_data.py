"""Fetch candlesticks and compute indicators per market."""
import time
from typing import Literal

from app.indicators import get_ema, get_macd, get_mid_prices
from app.markets import MARKETS
from app.services.lighter import candlesticks


def get_indicators(
    duration: Literal["5m", "4h"],
    market_id: int,
) -> dict[str, list[float]]:
    """Return midPrices, macd, ema20s (last 10 values)."""
    now_ms = int(time.time() * 1000)
    hours = 2 if duration == "5m" else 96
    start = now_ms - 1000 * 60 * 60 * hours
    data = candlesticks(
        market_id=market_id,
        resolution=duration,
        start_timestamp=start,
        end_timestamp=now_ms,
        count_back=50,
        set_timestamp_to_end=False,
    )
    sticks = data.get("candlesticks") or []
    mid_prices = get_mid_prices(sticks)
    ema20s = get_ema(mid_prices, 20)
    macd = get_macd(mid_prices)[-10:]
    return {
        "midPrices": [round(x, 3) for x in mid_prices[-10:]],
        "macd": [round(x, 3) for x in macd],
        "ema20s": [round(x, 3) for x in ema20s[-10:]],
    }
