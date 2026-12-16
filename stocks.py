# Projekt: Projekt Heli
# Autor: Ivan Drumov
# Kasutatud teek: yfinance
# Kasutatud andmeallikas: Yahoo Finance

import math

import yfinance as yf


def get_stock(symbol, name, exchange=""):
    """
    Hangib konkreetse aktsia või börsiindeksi andmed.

    Funktsioon kasutab yfinance teegi Ticker() funktsiooni,
    et saada aktsia hetkehind, eelmine sulgemishind
    ja valuuta.

    Seejärel kontrollitakse saadud andmete korrektsust
    ning arvutatakse hinna protsentuaalne muutus võrreldes
    eelmise sulgemishinnaga.

    Saadud andmed salvestatakse sõnastikku stock_data.
    Vea tekkimisel kuvatakse terminalis veateade ning
    tagastatakse olemasolevad andmed.
    """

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
    """
    Hangib populaarsete ettevõtete aktsiate andmed.

    Funktsioon läbib companies sõnastiku, kus on kirjas
    ettevõtete börsisümbolid ja nimed.

    Iga ettevõtte andmed saadakse get_stock() funktsiooni
    abil ning lisatakse stocks nimekirja.

    Funktsioon tagastab nimekirja, mille andmeid
    kuvatakse Stocks lehel.
    """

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
    """
    Hangib peamiste börsiindeksite andmed.

    Funktsioon läbib indices sõnastiku, mis sisaldab
    S&P 500, NASDAQ ja Dow Jonesi börsiindekseid.

    Iga indeksi väärtus ja protsentuaalne muutus saadakse
    get_stock() funktsiooni abil.

    Saadud andmed lisatakse result nimekirja, mis
    tagastatakse börsituru ülevaate kuvamiseks.
    """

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
    """
    Otsib aktsiaid kasutaja sisestatud otsingusõna järgi.

    Funktsioon kasutab yfinance teegi Search() funktsiooni,
    et otsida ettevõtteid nende nime või börsisümboli järgi.

    Otsing tagastab kuni kümme tulemust. Funktsioon
    kontrollib iga tulemuse tüüpi ning jätab alles
    ainult aktsiad ehk EQUITY tüüpi tulemused.

    Seejärel saadakse iga aktsia sümbol, ettevõtte nimi
    ja börsi nimi ning hangitakse täiendavad andmed
    get_stock() funktsiooni abil.

    Saadud andmed lisatakse stocks nimekirja,
    mis tagastatakse otsingutulemuste kuvamiseks.
    """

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
    """
    Hangib S&P 500 börsiindeksi viimase kuu ajaloolised andmed.

    Funktsioon kasutab yfinance teegi history() meetodit,
    et saada viimase kuu päevased börsiandmed.

    Saadud andmetest eemaldatakse read, kus sulgemishind
    puudub. Seejärel salvestatakse kuupäevad dates
    nimekirja ning sulgemishinnad prices nimekirja.

    Mõlemad nimekirjad tagastatakse sõnastikuna,
    mille andmeid kasutatakse Stocks lehel graafiku
    kuvamiseks Chart.js abil.

    Vea tekkimisel kuvatakse terminalis veateade
    ning tagastatakse tühjad nimekirjad.
    """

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

    # Aktsiate otsingu funktsiooni testimine.
    for stock in search_stocks("BMW"):
        print(stock)