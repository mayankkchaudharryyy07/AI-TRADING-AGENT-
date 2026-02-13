"""
Run the AI Trading Agent (Python).

Starts:
1. FastAPI server on port 3000 (same as original backend)
2. Background thread: agent loop every 5 minutes
3. Background thread: price tracker every 2 minutes

Usage:
  python run.py

Requires: .env with DATABASE_URL, OPENROUTER_API_KEY.
For order signing, Bun and lighter_signer_bridge.ts are required.
"""
import os
import sys
import threading
import time

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import uvicorn
from dotenv import load_dotenv

load_dotenv()


def agent_loop():
    """Run agent every 5 minutes."""
    from app.agent import run_agent_loop
    while True:
        try:
            run_agent_loop()
        except Exception as e:
            print(f"Agent loop error: {e}")
        time.sleep(60 * 5)


def price_tracker_loop():
    """Run price tracker every 2 minutes."""
    from app.price_tracker import run_price_tracker_loop
    run_price_tracker_loop(60 * 2)


def main():
    # Start background threads
    threading.Thread(target=agent_loop, daemon=True).start()
    threading.Thread(target=price_tracker_loop, daemon=True).start()
    # Start API
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=3000,
        reload=False,
    )


if __name__ == "__main__":
    main()
