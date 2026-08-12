from __future__ import annotations

import pandas as pd
import yfinance as yf


def fetch_stock_data(symbol: str, lookback_days: int, timeframe: str):
    ticker = yf.Ticker(symbol)
    data = ticker.history(period=f"{lookback_days}d", interval=timeframe, auto_adjust=False)

    if data is None or data.empty:
        raise ValueError(f"No data returned for {symbol}")

    data = data.reset_index()
    data.columns = [str(col).lower() for col in data.columns]
    return data


def get_latest_price(data: pd.DataFrame):
    if data.empty:
        return None
    return float(data["close"].iloc[-1])
