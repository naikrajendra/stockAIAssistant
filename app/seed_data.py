from __future__ import annotations

from pymongo import MongoClient

from app.config import settings


symbols = [
    {"symbol": "AAPL", "name": "Apple Inc.", "exchange": "NASDAQ", "active": True},
    {"symbol": "MSFT", "name": "Microsoft", "exchange": "NASDAQ", "active": True},
    {"symbol": "NVDA", "name": "NVIDIA", "exchange": "NASDAQ", "active": True},
    {"symbol": "AMZN", "name": "Amazon", "exchange": "NASDAQ", "active": True},
    {"symbol": "GOOG", "name": "Alphabet", "exchange": "NASDAQ", "active": True},
]


def seed_stock_list():
    client = MongoClient(settings.mongodb_uri)
    db = client[settings.mongodb_db]
    collection = db[settings.stocks_collection]
    collection.delete_many({})
    collection.insert_many(symbols)
    print(f"Inserted {len(symbols)} sample stock records into {settings.mongodb_db}.{settings.stocks_collection}")


if __name__ == "__main__":
    seed_stock_list()
