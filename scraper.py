import re
from serpapi import GoogleSearch

SERPAPI_KEY = "90799c85f5201b2d8799fe3e8ce420be1ffe267c37d631c3e23de5962df172da"  # keep your existing key here

SITE_META = {
    "Vijay Sales":                    {"logo": "V", "color": "#E31837"},
    "Reliance Digital":               {"logo": "R", "color": "#1A6DB5"},
    "JioMart Electronics":            {"logo": "J", "color": "#0070BA"},
    "Cashify":                        {"logo": "C", "color": "#FF6B35"},
    "Imagine Apple Premium Reseller": {"logo": "I", "color": "#555555"},
    "iNvent - Apple Premium Reseller":{"logo": "iN","color": "#444444"},
}

# Sites we trust and want to show
ALLOWED_SITES = [
    "vijay sales",
    "reliance digital",
    "jiomart",
    "cashify",
    "imagine apple",
    "invent",
]

def get_all_prices(query):
    try:
        params = {
            "engine": "google_shopping",
            "q": query,
            "gl": "in",
            "hl": "en",
            "api_key": SERPAPI_KEY
        }

        search = GoogleSearch(params)
        results = search.get_dict()
        shopping_results = results.get("shopping_results", [])

        prices = []
        seen_sites = set()

        for item in shopping_results:
            source = item.get("source", "")
            price_str = item.get("price", "")
            link = item.get("link", "#")

            # Only allow trusted sites
            source_lower = source.lower()
            if not any(allowed in source_lower for allowed in ALLOWED_SITES):
                continue

            # Skip duplicates
            if source in seen_sites:
                continue

            # Clean price
            digits = re.sub(r"[^\d]", "", price_str)
            if not digits:
                continue

            # Get logo/color or use defaults
            meta = SITE_META.get(source, {"logo": source[0].upper(), "color": "#888888"})

            seen_sites.add(source)
            prices.append({
                "site":   source,
                "price":  int(digits),
                "url":    link,
                "logo":   meta["logo"],
                "color":  meta["color"],
                "rating": 4.2,
            })

            if len(prices) >= 4:  # Show max 4 results
                break

        return prices

    except Exception as e:
        print(f"[SerpAPI] Error: {e}")
        return []


if __name__ == "__main__":
    results = get_all_prices("iphone 15")
    for r in results:
        print(r["site"], "→ ₹", r["price"])