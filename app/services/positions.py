"""Open positions from Lighter account API (with auth)."""
from typing import Any

from app.services.lighter import account_by_index


def get_open_positions(api_key: str, account_index: str) -> list[dict[str, Any]] | None:
    """Get positions for account; uses API key auth."""
    data = account_by_index(account_index, api_key=api_key)
    accounts = data.get("accounts") or []
    if not accounts:
        return None
    positions = accounts[0].get("positions") or []
    return [
        {
            "symbol": p.get("symbol"),
            "position": p.get("position"),
            "sign": "LONG" if p.get("sign") == 1 else "SHORT",
            "unrealizedPnl": p.get("unrealizedPnl"),
            "realizedPnl": p.get("realizedPnl"),
            "liquidationPrice": p.get("liquidationPrice"),
        }
        for p in positions
    ]
