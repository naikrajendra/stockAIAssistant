from __future__ import annotations

from app.indicators import calculate_ema, calculate_macd, calculate_rsi, calculate_sma
from app.patterns import detect_chart_pattern


def evaluate_stock(symbol: str, data):
    if data is None or data.empty:
        return None

    latest_price = float(data["close"].iloc[-1])
    rsi = calculate_rsi(data, 14)
    ema_20 = calculate_ema(data, 20)
    ema_50 = calculate_ema(data, 50)
    sma_20 = calculate_sma(data, 20)
    sma_50 = calculate_sma(data, 50)
    macd = calculate_macd(data)
    pattern, pattern_score = detect_chart_pattern(data)

    score = 0
    reasons = []

    if rsi is not None:
        if rsi < 30:
            score += 2
            reasons.append("RSI below 30 indicates oversold momentum")
        elif rsi > 70:
            score -= 2
            reasons.append("RSI above 70 indicates overbought momentum")
        else:
            reasons.append(f"RSI at {rsi:.2f} indicates neutral momentum")

    if ema_20 and ema_50:
        if latest_price > ema_20 > ema_50:
            score += 2
            reasons.append("Price above 20-day and 50-day EMA")
        elif latest_price < ema_20 < ema_50:
            score -= 2
            reasons.append("Price below 20-day and 50-day EMA")

    if sma_20 and sma_50:
        if latest_price > sma_20 > sma_50:
            score += 1
            reasons.append("Price above short-term SMA trend")
        elif latest_price < sma_20 < sma_50:
            score -= 1
            reasons.append("Price below short-term SMA trend")

    if macd:
        if macd["macd"] > macd["signal"]:
            score += 1
            reasons.append("MACD is above signal line")
        else:
            score -= 1
            reasons.append("MACD is below signal line")

    if pattern != "None":
        if pattern in {"Head and Shoulders", "Falling Wedge"}:
            score -= 2
            reasons.append(f"Classic {pattern} pattern suggests caution")
        elif pattern in {"Rising Wedge"}:
            score -= 1
            reasons.append(f"Classic {pattern} pattern may indicate weakening momentum")
        else:
            score += 1
            reasons.append(f"Pattern breakout context: {pattern}")

    trend = "Bullish" if score >= 3 else "Bearish" if score <= -3 else "Neutral"
    action = "Buy" if score >= 3 else "Sell" if score <= -3 else "Hold"

    confidence = min(95, max(50, 50 + score * 8 + int(pattern_score * 20)))

    return {
        "symbol": symbol,
        "price": round(latest_price, 2),
        "rsi": round(rsi, 2) if rsi is not None else None,
        "trend": trend,
        "action": action,
        "score": score,
        "pattern": pattern,
        "confidence": int(confidence),
        "reasons": reasons[:5],
    }
