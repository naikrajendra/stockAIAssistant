from __future__ import annotations

from datetime import datetime

from pymongo import MongoClient

from app.config import settings
from app.database import get_collection
from app.market_data import fetch_stock_data
from app.strategy import evaluate_stock


client = MongoClient(settings.mongodb_uri)
db = client[settings.mongodb_db]

_IN_MEMORY_SYMBOLS = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOG", "V", "PG", "KO", "COST", "XOM"]
_IN_MEMORY_ANALYSIS = []


def _mongo_available():
    try:
        client.admin.command("ping")
        return True
    except Exception:
        return False


def get_portfolio_by_name(name: str):
    if not _mongo_available():
        return None

    try:
        collection = get_collection(settings.portfolios_collection)
        return collection.find_one({"name": name})
    except Exception:
        return None


def add_stock_to_portfolio(portfolio_name: str, symbol: str):
    if not _mongo_available():
        raise ValueError("MongoDB is not available. Connect to the stockdb database to manage portfolios.")

    symbol = symbol.strip().upper()
    collection = get_collection(settings.portfolios_collection)
    portfolio = collection.find_one({"name": portfolio_name})
    if not portfolio:
        raise ValueError(f"Portfolio '{portfolio_name}' does not exist.")

    if any(item.get("symbol") == symbol for item in portfolio.get("stocks", [])):
        return portfolio

    collection.update_one(
        {"name": portfolio_name},
        {"$push": {"stocks": {"symbol": symbol, "added_at": datetime.utcnow()}}},
    )
    return collection.find_one({"name": portfolio_name})


def create_portfolio(name: str, description: str = ""):
    if not _mongo_available():
        raise ValueError("MongoDB is not available. Create portfolios only in the stockdb database.")

    collection = get_collection(settings.portfolios_collection)
    if collection.find_one({"name": name}):
        raise ValueError(f"Portfolio '{name}' already exists.")

    portfolio = {
        "name": name,
        "description": description,
        "stocks": [],
        "created_at": datetime.utcnow(),
    }
    collection.insert_one(portfolio)
    return portfolio


def delete_portfolio(portfolio_name: str):
    if not _mongo_available():
        raise ValueError("MongoDB is not available. Delete portfolios from the stockdb database.")

    collection = get_collection(settings.portfolios_collection)
    result = collection.delete_one({"name": portfolio_name})
    if result.deleted_count == 0:
        raise ValueError(f"Portfolio '{portfolio_name}' does not exist.")
    return True


def list_portfolios():
    if not _mongo_available():
        return []

    try:
        collection = get_collection(settings.portfolios_collection)
        return list(collection.find().sort("name", 1))
    except Exception:
        return []


def get_stock_symbol_list():
    if not _mongo_available():
        return []

    try:
        collection = get_collection(settings.stocks_collection)
        symbols = []
        for item in collection.find({}):
            symbol = item.get("symbol") or item.get("ticker")
            if symbol:
                symbols.append(str(symbol).upper())
        return sorted(set(symbols))
    except Exception:
        return []


def save_stock_symbol(symbol: str):
    if not _mongo_available():
        raise ValueError("MongoDB is not available. Save symbols only to the stockdb database.")

    value = symbol.strip().upper()
    if not value:
        raise ValueError("Symbol is required.")

    collection = get_collection(settings.stocks_collection)
    if collection.find_one({"symbol": value}):
        return collection.find_one({"symbol": value})

    doc = {"symbol": value, "active": True, "created_at": datetime.utcnow()}
    collection.insert_one(doc)
    return doc


def get_recommendations_for_portfolio(portfolio_name: str):
    portfolio = get_portfolio_by_name(portfolio_name)
    if not portfolio:
        return []

    results = []
    for entry in portfolio.get("stocks", []):
        symbol = entry.get("symbol")
        if not symbol:
            continue

        try:
            data = fetch_stock_data(symbol, settings.lookback_days, settings.timeframe)
            recommendation = evaluate_stock(symbol, data)
            if recommendation:
                recommendation["portfolio_name"] = portfolio_name
                recommendation["date"] = datetime.utcnow().strftime("%Y-%m-%d")
                results.append(recommendation)
        except Exception:
            continue

    return results


def save_recommendation_record(record: dict):
    if not _mongo_available():
        return record

    collection = get_collection(settings.analysis_collection)
    record["created_at"] = datetime.utcnow()
    collection.insert_one(record)
    return record


def get_daily_recommendations():
    if not _mongo_available():
        return []

    collection = get_collection(settings.analysis_collection)
    return list(collection.find().sort("created_at", -1).limit(200))
