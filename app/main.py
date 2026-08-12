from __future__ import annotations

from app.config import settings
from app.database import ensure_indexes
from app.market_data import fetch_stock_data
from app.mongo_client import ensure_default_stocks, get_stocks_from_db, save_analysis
from app.strategy import evaluate_stock


def run_analysis():
    ensure_indexes()
    symbols = get_stocks_from_db()
    if not symbols:
        print("No stocks found in MongoDB. Seeding default sample stock list...")
        ensure_default_stocks()
        symbols = get_stocks_from_db()

    if not symbols:
        print("No stocks available to analyze.")
        return []

    results = []

    for symbol in symbols:
        try:
            data = fetch_stock_data(symbol, settings.lookback_days, settings.timeframe)
            recommendation = evaluate_stock(symbol, data)
            if recommendation:
                results.append(recommendation)
        except Exception as exc:
            print(f"Skipping {symbol}: {exc}")

    save_analysis(results)
    return results


if __name__ == "__main__":
    analysis = run_analysis()
    for item in analysis:
        print(item)
