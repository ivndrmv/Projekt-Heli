# Projekt: Projekt Heli
# Autorid: Ivan Drumov, Andre Jaanikesing
# Kasutatud teegid: Flask, yfinance
# Kasutatud andmeallikas: Yahoo Finance
# Graafikute kuvamine: Chart.js
#
# Programmi käivitamine:
# 1. Paigalda vajalikud teegid:
#    pip install flask yfinance
# 2. Käivita programm:
#    python Backend.py
# 3. Ava veebilehitsejas:
#    http://127.0.0.1:5000
#
# Internetiühendus on vajalik börsiandmete
# ja graafikute laadimiseks.

from datetime import datetime

from flask import (
    Flask, render_template, request,
    redirect, url_for, make_response
)

from stocks import (
    get_popular_stocks, get_indices,
    search_stocks, get_history
)


app = Flask(__name__)

transactions_db = []



@app.route("/")
@app.route("/Overview")
def overview():
    """
Kuvab kasutajale rahaasjade ülevaate.

Funktsioon läbib transactions_db nimekirja ning arvutab
sissetulekud, väljaminekud ja kogusaldo.

Seejärel edastab funktsioon arvutatud summad ja kõik
tehingud Overview.html failile, kus need kuvatakse.
"""

    total_income = 0.0
    total_spending = 0.0

    for t in transactions_db:
        amount = float(t.get('amount', 0))

        if t.get("type") == "income":
            total_income += amount
        elif t.get("type") == "spending":
            total_spending += amount

    net_income = total_income - total_spending
    total_balance = net_income

    return render_template("Overview.html",
        transactions=transactions_db[::-1],
        total_balance=total_balance,
        total_income=total_income,
        total_spending=total_spending,
        net_income=net_income
    )
@app.route("/Transactions")
def transactions():
    """
Avab Transaction.html veebilehe.

Funktsioon kasutab render_template() meetodit,
et kuvada kasutajale tehingu lisamise vorm.
    """
    return render_template("Transaction.html")

@app.route("/add_transactions", methods=["GET", "POST"])
def add_transactions():
    
    """
Võimaldab kasutajal lisada uue tehingu.

GET-päring kuvab tehingu lisamise vormi.
POST-päring loeb HTML-vormist tehingu andmed
request.form.get() abil.

Saadud andmed salvestatakse sõnastikuna
transactions_db nimekirja append() meetodiga.

Pärast salvestamist suunatakse kasutaja
tagasi Overview lehele.
"""

    if request.method == "POST":
        t_type = request.form.get("type")
        amount = request.form.get("amount")
        date = request.form.get("date")
        description = request.form.get("description")
        category = request.form.get("category")
        account = request.form.get("account")


        transactions_db.append({
            "type": t_type,
            "amount": amount,
            "date": date,
            "description": description,
            "category": category,
            "account": account

        })
    
        print("Uus transaktsioon", transactions_db[-1])

        return redirect(url_for("overview"))
    
    return render_template("Transaction.html")



@app.route("/Stocks")
def stocks_page():
    """
    Kuvab kasutajale aktsiaturu ülevaate ja aktsiate otsingu.

    Funktsioon kasutab get_indices() ja get_history()
    funktsioone, et saada börsiindeksite andmed ning
    S&P 500 viimase kuu hinnad graafiku kuvamiseks.

    Kui kasutaja sisestab otsingusõna, kasutatakse
    search_stocks() funktsiooni sobivate aktsiate leidmiseks.
    Kui otsingusõna puudub, kuvatakse populaarsed aktsiad
    get_popular_stocks() funktsiooni abil.

    Andmete laadimisel tekkinud otsinguvigade korral
    kuvatakse kasutajale vastav veateade.

    Seejärel edastatakse saadud andmed ja uuendamise
    kellaaeg Stocks.html failile, kus need kuvatakse.

    Cache-Control päis takistab lehe vahemällu salvestamist.
    """

    query = request.args.get("query", "").strip()

    indices = get_indices()
    history = get_history()

    error = ""

    if query:

        try:
            stocks = search_stocks(query)

        except Exception as e:
            print(e)
            stocks = []
            error = "Could not load search results."

    else:
        stocks = get_popular_stocks()

    updated = datetime.now().strftime("%d.%m.%Y %H:%M:%S")

    response = make_response(render_template(
        "Stocks.html",
        stocks=stocks,
        indices=indices,
        history=history,
        query=query,
        updated=updated,
        error=error
    ))

    response.headers["Cache-Control"] = "no-store"

    return response

@app.route("/Accounts")
def accounts_page():
    """
    Kuvab kasutajale sisselogimislehe.

    Funktsioon kasutab render_template() funktsiooni,
    et kuvada Accounts.html failis olev sisselogimisvorm.

    Sisselogimise funktsionaalsus ei ole veel realiseeritud,
    mistõttu nupule „Log in“ vajutamine lihtsalt uuendab
    lehekülge. Kasutajanimi ja parool on eelnevalt
    sisestatud.
    """
    return render_template("Accounts.html")

def main():

    """
    Käivitab Flaski veebiserveri.
    """
    app.run()

if __name__ == "__main__":
    main()