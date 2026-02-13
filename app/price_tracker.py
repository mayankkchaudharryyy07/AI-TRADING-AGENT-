"""Background job: record portfolio size for each model every 2 minutes."""
import time

from app.db import SessionLocal
from app.models import Models, PortfolioSize
from app.services.portfolio import get_portfolio


def run_price_tracker_once():
    from app.db import _init, SessionLocal
    _init()
    db = SessionLocal()
    try:
        models = db.query(Models).all()
        for model in models:
            portfolio = get_portfolio(model.accountIndex)
            db.add(
                PortfolioSize(
                    modelId=model.id,
                    netPortfolio=portfolio["total"],
                )
            )
        db.commit()
    finally:
        db.close()


def run_price_tracker_loop(interval_seconds: int = 60 * 2):
    """Run every interval_seconds (default 2 min)."""
    while True:
        try:
            run_price_tracker_once()
        except Exception as e:
            print(f"Price tracker error: {e}")
        time.sleep(interval_seconds)
