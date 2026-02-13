"""Market definitions matching the TypeScript MARKETS."""
from typing import TypedDict


class MarketInfo(TypedDict):
    marketId: int
    priceDecimals: int
    qtyDecimals: int
    clientOrderIndex: int


MARKETS: dict[str, MarketInfo] = {
    "SOL": {
        "marketId": 2,
        "priceDecimals": 1000,
        "qtyDecimals": 1000,
        "clientOrderIndex": 2,
    },
    "ZEC": {
        "marketId": 90,
        "priceDecimals": 1000,
        "qtyDecimals": 1000,
        "clientOrderIndex": 3,
    },
    "HYPE": {
        "marketId": 24,
        "priceDecimals": 10000,
        "qtyDecimals": 100,
        "clientOrderIndex": 4,
    },
}
