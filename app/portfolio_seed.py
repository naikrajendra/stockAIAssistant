from app.database import ensure_indexes, get_collection
from app.config import settings


PORTFOLIOS = [
    {
        "name": "Dividend portfolio",
        "description": "Income-focused and lower volatility names",
        "stocks": [
            {"symbol": "V", "added_at": "2026-01-01T00:00:00Z"},
            {"symbol": "PG", "added_at": "2026-01-01T00:00:00Z"},
            {"symbol": "KO", "added_at": "2026-01-01T00:00:00Z"},
        ],
    },
    {
        "name": "Growth portfolio",
        "description": "High-upside growth names",
        "stocks": [
            {"symbol": "MSFT", "added_at": "2026-01-01T00:00:00Z"},
            {"symbol": "NVDA", "added_at": "2026-01-01T00:00:00Z"},
            {"symbol": "AMZN", "added_at": "2026-01-01T00:00:00Z"},
        ],
    },
    {
        "name": "Stable portfolio",
        "description": "Defensive and steadier names",
        "stocks": [
            {"symbol": "AAPL", "added_at": "2026-01-01T00:00:00Z"},
            {"symbol": "COST", "added_at": "2026-01-01T00:00:00Z"},
            {"symbol": "XOM", "added_at": "2026-01-01T00:00:00Z"},
        ],
    },
]


def seed_default_portfolios():
    ensure_indexes()
    collection = get_collection(settings.portfolios_collection)
    collection.delete_many({})
    collection.insert_many(PORTFOLIOS)
    print(f"Seeded {len(PORTFOLIOS)} default portfolios.")


if __name__ == "__main__":
    seed_default_portfolios()
