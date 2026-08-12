# StockAIAssistant

A Python-based stock assistant that reads stock symbols from a local MongoDB collection, fetches historical price data from Yahoo Finance, analyzes trend and technical indicators, and suggests a daily action: Buy, Hold, or Sell.

## Features

- Reads stock tickers from MongoDB
- Pulls price history with Yahoo Finance
- Calculates RSI, EMA, SMA, and MACD
- Detects common chart patterns such as head and shoulders and wedge patterns
- Scores each stock and recommends a daily action
- Writes analysis results back into MongoDB

## MongoDB data format

The app expects a collection named `stocks` in your local MongoDB instance.

Example document:

```json
{
  "symbol": "AAPL",
  "name": "Apple Inc.",
  "exchange": "NASDAQ",
  "active": true
}
```

You can also use `ticker` instead of `symbol`.

## Setup

1. Install Python 3.10+
2. Create a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Start MongoDB locally.
5. Copy `.env.example` to `.env` and update values if needed.

## Run the assistant

```bash
python -m app.main
```

The script will:

- load stock symbols from MongoDB
- fetch market data for each symbol
- compute indicators and chart patterns
- recommend Buy / Hold / Sell
- store the results in the configured analysis collection

## Example output

```json
[
  {
    "symbol": "AAPL",
    "action": "Buy",
    "confidence": 74,
    "score": 7,
    "rsi": 31.2,
    "price": 214.76,
    "trend": "Bullish",
    "pattern": "None",
    "reasons": [
      "RSI below 35 indicates oversold momentum",
      "Price above 20-day EMA and 50-day EMA",
      "MACD trending upward"
    ]
  }
]
```

## Notes

- Yahoo Finance is used as the preferred data source.
- If the market is closed or the symbol is invalid, the app will skip that stock.
- The recommendation engine is intentionally rule-based so it remains easy to extend with ML or LLM-based scoring later.
