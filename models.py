from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.postgresql import JSON
from datetime import datetime

db = SQLAlchemy()

class Result(db.Model):
    """Stores scrape results per URL/query."""
    __tablename__ = 'results'

    id                  = db.Column(db.Integer, primary_key=True)
    url                 = db.Column(db.String())
    result_all          = db.Column(JSON)
    result_no_stop_words = db.Column(JSON)

    def __init__(self, url, result_all, result_no_stop_words):
        self.url                  = url
        self.result_all           = result_all
        self.result_no_stop_words = result_no_stop_words

    def __repr__(self):
        return '<Result id={}>'.format(self.id)


class PriceHistory(db.Model):
    """
    Stores a price snapshot for a product on a given site.
    Every time a user searches, save a row here — over time
    this builds up the 6-month history shown in the chart.
    """
    __tablename__ = 'price_history'

    id          = db.Column(db.Integer, primary_key=True)
    query_text  = db.Column(db.String(), nullable=False)   # e.g. "iphone 15"
    site        = db.Column(db.String(), nullable=False)   # e.g. "Amazon"
    price       = db.Column(db.Integer, nullable=False)    # e.g. 71999
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __init__(self, query_text, site, price):
        self.query_text = query_text
        self.site  = site
        self.price = price

    def __repr__(self):
        return '<PriceHistory query={} site={} price={}>'.format(
            self.query, self.site, self.price)