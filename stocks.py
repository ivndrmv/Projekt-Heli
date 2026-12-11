
import yfinance as yf
import math


def get_stock(symbol, name, exchange=""):

    stock_data = {
        "symbol": symbol,
        "name": name,
        "exchange": exchange,
        "price": None,
        "change": None,
        "currency": ""
    }

    try:
        stock = yf.Ticker(symbol)

        price = float(stock.fast_info["last_price"])
        previous_price = float(stock.fast_info["previous_close"])
        currency = stock.fast_info["currency"]

        if not math.isfinite(price):
            return stock_data

        if not math.isfinite(previous_price) or previous_price <= 0:
            return stock_data

        change = (price - previous_price) / previous_price * 100

        stock_data["price"] = round(price, 2)
        stock_data["change"] = round(change, 2)
        stock_data["currency"] = currency

    except Exception as error:
        print(symbol, error)

    return stock_data


def get_popular_stocks():

    companies = {
        "AAPL": "Apple Inc.",
        "NVDA": "NVIDIA Corporation",
        "MSFT": "Microsoft Corporation",
        "TSLA": "Tesla Inc.",
        "AMZN": "Amazon.com Inc."
    }

    stocks = []

    for symbol, name in companies.items():

        stock = get_stock(symbol, name, "NASDAQ")

        stocks.append(stock)

    return stocks


def get_indices():

    indices = {
        "^GSPC": "S&P 500",
        "^IXIC": "NASDAQ",
        "^DJI": "Dow Jones"
    }

    result = []

    for symbol, name in indices.items():

        index = get_stock(symbol, name)

        result.append(index)

    return result


def search_stocks(query):

    stocks = []

    search = yf.Search(
        query,
        max_results=10,
        news_count=0,
        lists_count=0,
        enable_fuzzy_query=True
    )

    for result in search.quotes:

        if result.get("quoteType") != "EQUITY":
            continue

        symbol = result["symbol"]

        name = result.get(
            "longname",
            result.get("shortname", symbol)
        )

        exchange = result.get("exchDisp", "")

        stock = get_stock(symbol, name, exchange)

        stocks.append(stock)

    return stocks


def get_history():

    try:
        stock = yf.Ticker("^GSPC")

        history = stock.history(
            period="1mo",
            interval="1d",
            auto_adjust=False
        )

        history = history.dropna(subset=["Close"])

        dates = history.index.strftime("%d.%m").tolist()
        prices = history["Close"].round(2).tolist()

        return {
            "dates": dates,
            "prices": prices
        }

    except Exception as error:
        print(error)

        return {
            "dates": [],
            "prices": []
        }


if __name__ == "__main__":

    for stock in search_stocks("BMW"):
        print(stock)
