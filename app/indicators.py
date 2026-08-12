from __future__ import annotations

import numpy as np
import pandas as pd


def calculate_rsi(data: pd.DataFrame, period: int = 14):
    if len(data) < period + 1:
        return None

    close = data["close"].astype(float)
    delta = close.diff()
    gain = delta.where(delta > 0, 0)
    loss = (-delta).where(delta < 0, 0)

    avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return float(rsi.iloc[-1])


def calculate_ema(data: pd.DataFrame, period: int):
    if data.empty:
        return None
    return float(data["close"].ewm(span=period, adjust=False).mean().iloc[-1])


def calculate_sma(data: pd.DataFrame, period: int):
    if len(data) < period:
        return None
    return float(data["close"].rolling(window=period).mean().iloc[-1])


def calculate_macd(data: pd.DataFrame):
    if data.empty:
        return None

    close = data["close"].astype(float)
    ema_fast = close.ewm(span=12, adjust=False).mean()
    ema_slow = close.ewm(span=26, adjust=False).mean()
    macd = ema_fast - ema_slow
    signal = macd.ewm(span=9, adjust=False).mean()
    histogram = macd - signal

    return {
        "macd": float(macd.iloc[-1]),
        "signal": float(signal.iloc[-1]),
        "histogram": float(histogram.iloc[-1]),
    }


def detect_pattern(data: pd.DataFrame):
    close = data["close"].astype(float)
    latest = close.iloc[-1]
    previous = close.iloc[-2] if len(close) > 1 else latest

    if latest > previous:
        return "Bullish continuation"
    if latest < previous:
        return "Bearish continuation"
    return "Neutral"
