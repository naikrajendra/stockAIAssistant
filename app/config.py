from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    mongodb_uri: str = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    mongodb_db: str = os.getenv("MONGODB_DB", "stockdb")
    stocks_collection: str = os.getenv("MONGODB_STOCKS_COLLECTION", "stocks")
    portfolios_collection: str = os.getenv("MONGODB_PORTFOLIOS_COLLECTION", "portfolios")
    analysis_collection: str = os.getenv("MONGODB_ANALYSIS_COLLECTION", "daily_analysis")
    lookback_days: int = int(os.getenv("LOOKBACK_DAYS", "180"))
    timeframe: str = os.getenv("TIMEFRAME", "1d")
    default_currency: str = os.getenv("DEFAULT_CURRENCY", "USD")
    flask_host: str = os.getenv("FLASK_HOST", "0.0.0.0")
    flask_port: int = int(os.getenv("FLASK_PORT", "5000"))


settings = Settings()
