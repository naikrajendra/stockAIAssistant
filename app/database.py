from __future__ import annotations

from pymongo import MongoClient
from pymongo.errors import PyMongoError

from app.config import settings


client = MongoClient(settings.mongodb_uri)
db = client[settings.mongodb_db]


def get_collection(name: str):
    return db[name]


def ensure_indexes():
    try:
        get_collection(settings.stocks_collection).create_index("symbol", unique=True)
        get_collection(settings.portfolios_collection).create_index("name", unique=True)
        get_collection(settings.analysis_collection).create_index([("symbol", 1), ("date", 1)], unique=False)
    except PyMongoError:
        pass
