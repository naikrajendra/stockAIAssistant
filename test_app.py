from __future__ import annotations

from app.mongo_client import DEFAULT_STOCKS, ensure_default_stocks, get_stocks_from_db


def test_default_stock_seed_when_collection_empty(monkeypatch):
    class FakeCollection:
        def __init__(self):
            self.docs = []

        def count_documents(self, query):
            return len(self.docs)

        def insert_many(self, items):
            self.docs.extend(items)
            return type("InsertResult", (), {"inserted_ids": list(range(len(items)))})()

        def find(self, query):
            return list(self.docs)

    fake_db = {"stocks": FakeCollection()}

    monkeypatch.setattr("app.mongo_client.stocks_collection", fake_db["stocks"])

    inserted = ensure_default_stocks()
    result = get_stocks_from_db()

    assert inserted != []
    assert result == [doc["symbol"] for doc in DEFAULT_STOCKS]
