"""Application configuration. Load .env via python-dotenv (see run.py)."""
import os
from types import SimpleNamespace


def get_settings():
    """Return settings from environment (use .env file)."""
    return SimpleNamespace(
        database_url=os.getenv("DATABASE_URL", ""),
        openrouter_api_key=os.getenv("OPENROUTER_API_KEY", ""),
        base_url=os.getenv("BASE_URL", "https://mainnet.zklighter.elliot.ai"),
        api_key_index=int(os.getenv("API_KEY_INDEX", "2")),
        signer_bridge_path=os.getenv("SIGNER_BRIDGE_PATH", "lighter_signer_bridge.ts"),
        bun_path=os.getenv("BUN_PATH", "bun"),
    )
