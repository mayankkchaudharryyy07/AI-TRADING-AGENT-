"""Portfolio: get total and available balance."""
from app.services.lighter import account_by_index


def get_portfolio(account_index: str) -> dict[str, str]:
    """Returns {total, available} from account by index (no auth)."""
    data = account_by_index(account_index, api_key=None)
    accounts = data.get("accounts") or []
    if not accounts:
        return {"total": "0", "available": "0"}
    acc = accounts[0]
    return {
        "total": str(acc.get("collateral", "0")),
        "available": str(acc.get("available_balance", "0")),
    }
