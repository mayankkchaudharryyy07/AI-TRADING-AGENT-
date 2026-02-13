"""Call the Bun/TS signer bridge for createOrder and closeAll."""
import json
import subprocess
import sys
from pathlib import Path

from app.config import get_settings


def _bridge_path() -> Path:
    root = Path(__file__).resolve().parent.parent.parent
    return root / get_settings().signer_bridge_path


def _run_bridge(payload: dict) -> dict:
    """Run the signer bridge with JSON payload on stdin; return parsed JSON from stdout."""
    bridge = _bridge_path()
    if not bridge.exists():
        raise FileNotFoundError(
            f"Signer bridge not found at {bridge}. Install Bun and ensure lighter_signer_bridge.ts exists."
        )
    proc = subprocess.run(
        [get_settings().bun_path, "run", str(bridge)],
        input=json.dumps(payload).encode(),
        capture_output=True,
        timeout=60,
        cwd=str(bridge.parent),
    )
    out = proc.stdout.decode().strip()
    err = proc.stderr.decode().strip()
    if err:
        sys.stderr.write(err + "\n")
    if proc.returncode != 0:
        raise RuntimeError(f"Signer bridge failed: {out or err}")
    return json.loads(out) if out else {}


def create_position_via_bridge(
    api_key: str,
    account_index: str,
    symbol: str,
    side: str,
    quantity: float,
) -> None:
    """Open a position via the Bun signer bridge. Side is LONG or SHORT."""
    result = _run_bridge({
        "action": "createOrder",
        "account": {"apiKey": api_key, "accountIndex": account_index},
        "params": {"symbol": symbol, "side": side, "quantity": quantity},
    })
    if not result.get("ok"):
        raise RuntimeError(result.get("error", "createOrder failed"))


def close_all_via_bridge(api_key: str, account_index: str) -> None:
    """Close all positions via the Bun signer bridge."""
    result = _run_bridge({
        "action": "closeAll",
        "account": {"apiKey": api_key, "accountIndex": account_index},
    })
    if not result.get("ok"):
        raise RuntimeError(result.get("error", "closeAll failed"))
