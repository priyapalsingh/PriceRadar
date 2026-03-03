from flask import Flask, render_template, request
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.config.from_object(os.environ['APP_SETTINGS'])
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

from models import db
db.init_app(app)
from models import Result, PriceHistory
from scraper import get_all_prices


def get_price_history(query):
    try:
        from sqlalchemy import func
        from datetime import datetime, timedelta

        sites = ["Vijay Sales", "Reliance Digital", "JioMart Electronics", "Cashify"]
        months = []

        for i in range(5, -1, -1):
            target = datetime.utcnow().replace(day=1) - timedelta(days=i * 30)
            month_label = target.strftime("%b")
            entry = {"date": month_label}

            for site in sites:
                row = PriceHistory.query.filter(
                    PriceHistory.query_text == query.lower(),
                    PriceHistory.site == site,
                    func.strftime('%Y-%m', PriceHistory.recorded_at) ==
                    target.strftime('%Y-%m')
                ).order_by(PriceHistory.recorded_at.desc()).first()
                entry[site] = row.price if row else None

            months.append(entry)

        has_data = any(
            any(v for k, v in m.items() if k != "date")
            for m in months
        )
        return months if has_data else []

    except Exception as e:
        print(f"[History] Error: {e}")
        return []


def save_prices_to_history(query, results):
    try:
        for r in results:
            entry = PriceHistory(
                query_text=query.lower(),
                site=r["site"],
                price=r["price"]
            )
            db.session.add(entry)
        db.session.commit()
    except Exception as e:
        print(f"[Save History] Error: {e}")
        db.session.rollback()


@app.route('/', methods=['GET', 'POST'])
def index():
    results = []
    history = []
    errors  = []
    query   = ""

    if request.method == 'POST':
        query = request.form.get('product', '').strip()

        if not query:
            errors.append("Please enter a product name.")
        else:
            results = get_all_prices(query)

            if not results:
                errors.append(
                    "No results found. The sites may be blocking scraping. "
                    "Try a different product name."
                )
            else:
                save_prices_to_history(query, results)

            history = get_price_history(query)

    return render_template('index.html',
                           results=results,
                           history=history,
                           errors=errors,
                           query=query)


if __name__ == '__main__':
    app.run(debug=True)