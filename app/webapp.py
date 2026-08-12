from __future__ import annotations

import os

from flask import Flask, redirect, render_template, request, url_for

from app.config import settings
from app.services import (
    add_stock_to_portfolio,
    create_portfolio,
    delete_portfolio,
    get_daily_recommendations,
    get_portfolio_by_name,
    get_recommendations_for_portfolio,
    get_stock_symbol_list,
    list_portfolios,
    save_stock_symbol,
    save_recommendation_record,
)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
app = Flask(__name__, template_folder=os.path.join(BASE_DIR, "templates"), static_folder=os.path.join(BASE_DIR, "static"))
SORTABLE_FIELDS = {"symbol", "action", "trend", "rsi", "price", "confidence", "portfolio_name"}


def sort_recommendations(items, sort_by: str | None = None, direction: str = "desc"):
    if not items:
        return []

    field = sort_by or "confidence"
    if field not in SORTABLE_FIELDS:
        field = "confidence"

    reverse = direction.lower() == "desc"

    def _value(item):
        value = item.get(field)
        if field in {"rsi", "price", "confidence"}:
            try:
                return float(value)
            except (TypeError, ValueError):
                return float("-inf")
        return str(value or "").lower()

    return sorted(items, key=_value, reverse=reverse)


@app.route("/")
def index():
    portfolios = list_portfolios()
    portfolio_rows = []
    for portfolio in portfolios:
        portfolio_rows.append({
            "name": portfolio.get("name"),
            "description": portfolio.get("description", ""),
            "stocks": portfolio.get("stocks", []),
            "recommendations": get_recommendations_for_portfolio(portfolio.get("name")),
        })

    return render_template("index.html", portfolios=portfolio_rows, all_symbols=get_stock_symbol_list())


@app.route("/portfolio/create", methods=["POST"])
def create_portfolio_route():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    if not name:
        return redirect(url_for("index"))

    try:
        create_portfolio(name, description)
    except ValueError:
        pass

    return redirect(url_for("index"))


@app.route("/symbol/add", methods=["POST"])
def add_symbol_route():
    symbol = request.form.get("symbol", "").strip()
    if symbol:
        try:
            save_stock_symbol(symbol)
        except ValueError:
            pass
    return redirect(url_for("index"))


@app.route("/portfolio/<portfolio_name>/add-symbol", methods=["POST"])
def add_symbol_to_portfolio_route(portfolio_name):
    symbol = request.form.get("symbol", "").strip()
    if symbol:
        try:
            add_stock_to_portfolio(portfolio_name, symbol)
        except ValueError:
            pass
    return redirect(url_for("index"))


@app.route("/portfolio/<portfolio_name>/delete", methods=["POST"])
def delete_portfolio_route(portfolio_name):
    try:
        delete_portfolio(portfolio_name)
    except ValueError:
        pass
    return redirect(url_for("index"))


@app.route("/portfolio/<portfolio_name>/analyze")
def analyze_portfolio_route(portfolio_name):
    recommendations = get_recommendations_for_portfolio(portfolio_name)
    for item in recommendations:
        save_recommendation_record(item)

    return redirect(url_for("index"))


@app.route("/recommendations")
def recommendations_page():
    sort_by = request.args.get("sort", "confidence")
    direction = request.args.get("direction", "desc")
    recommendations = sort_recommendations(get_daily_recommendations(), sort_by=sort_by, direction=direction)
    return render_template(
        "recommendations.html",
        recommendations=recommendations,
        sort_by=sort_by,
        direction=direction,
    )


@app.route("/portfolio/<portfolio_name>")
def portfolio_detail(portfolio_name):
    sort_by = request.args.get("sort", "confidence")
    direction = request.args.get("direction", "desc")
    portfolio = get_portfolio_by_name(portfolio_name)
    recommendations = sort_recommendations(
        get_recommendations_for_portfolio(portfolio_name),
        sort_by=sort_by,
        direction=direction,
    )
    return render_template(
        "portfolio_detail.html",
        portfolio=portfolio,
        recommendations=recommendations,
        sort_by=sort_by,
        direction=direction,
    )


if __name__ == "__main__":
    app.run(host=settings.flask_host, port=settings.flask_port, debug=True)
