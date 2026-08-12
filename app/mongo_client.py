from __future__ import annotations

from pymongo import MongoClient

from app.config import settings


DEFAULT_STOCKS = [
    {"symbol": "AAPL", "name": "Apple Inc.", "exchange": "NASDAQ", "active": True},
    {"symbol": "MSFT", "name": "Microsoft", "exchange": "NASDAQ", "active": True},
    {"symbol": "NVDA", "name": "NVIDIA", "exchange": "NASDAQ", "active": True},
    {"symbol": "AMZN", "name": "Amazon", "exchange": "NASDAQ", "active": True},
    {"symbol": "GOOG", "name": "Alphabet", "exchange": "NASDAQ", "active": True},
]


client = MongoClient(settings.mongodb_uri)
db = client[settings.mongodb_db]
stocks_collection = db[settings.stocks_collection]
analysis_collection = db[settings.analysis_collection]


def ensure_default_stocks():
    try:
        if stocks_collection.count_documents({}) > 0:
            return []

        inserted = stocks_collection.insert_many(DEFAULT_STOCKS)
        return inserted.inserted_ids
    except Exception:
        return []


def get_stocks_from_db():
    ensure_default_stocks()
    documents = stocks_collection.find({})
    symbols = []

    for doc in documents:
        if not doc:
            continue

        symbol = doc.get("symbol") or doc.get("ticker")
        if symbol:
            symbols.append(str(symbol).upper())

    return symbols


def save_analysis(results):
    if not results:
        return

    analysis_collection.insert_many(results)
