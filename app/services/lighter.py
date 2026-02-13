"""Lighter API: candlesticks, account (portfolio and positions)."""
import time
from typing import Any

import httpx

from app.config import get_settings

BASE_URL = get_settings().base_url


def candlesticks(
    market_id: int,
    resolution: str,
    start_timestamp: int,
    end_timestamp: int,
    count_back: int,
    set_timestamp_to_end: bool = False,
) -> dict[str, Any]:
    """GET /api/v1/candlesticks."""
    with httpx.Client(timeout=30.0) as client:
        r = client.get(
            f"{BASE_URL}/api/v1/candlesticks",
            params={
                "market_id": market_id,
                "resolution": resolution,
                "start_timestamp": start_timestamp,
                "end_timestamp": end_timestamp,
                "count_back": count_back,
                "set_timestamp_to_end": set_timestamp_to_end,
            },
        )
        r.raise_for_status()
        return r.json()


def account_by_index(account_index: str, api_key: str | None = None) -> dict[str, Any]:
    """GET /api/v1/account?by=index&value=<account_index>. Optional auth for positions."""
    headers = {}
    if api_key:
        headers["Authorization"] = api_key
    with httpx.Client(timeout=15.0) as client:
        r = client.get(
            f"{BASE_URL}/api/v1/account",
            params={"by": "index", "value": account_index},
            headers=headers or None,
        )
        r.raise_for_status()
        return r.json()


def next_nonce(account_index: int, api_key_index: int) -> int:
    """GET /api/v1/nextNonce."""
    with httpx.Client(timeout=10.0) as client:
        r = client.get(
            f"{BASE_URL}/api/v1/nextNonce",
            params={
                "account_index": account_index,
                "api_key_index": api_key_index,
            },
        )
        r.raise_for_status()
        data = r.json()
        return int(data.get("nonce", 0))


def send_tx(tx_type: int, tx_info: str, price_protection: bool = True) -> dict[str, Any]:
    """POST /api/v1/sendTx. Requires signed tx_info from signer."""
    with httpx.Client(timeout=15.0) as client:
        r = client.post(
            f"{BASE_URL}/api/v1/sendTx",
            json={
                "tx_type": tx_type,
                "tx_info": tx_info,
                "price_protection": price_protection,
            },
        )
        r.raise_for_status()
        return r.json()
