from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import nltk
from nltk.tokenize import word_tokenize

app = Flask(__name__)
CORS(app)  # allow frontend requests

# Mock sustainability scores
sustainability_scores = {
    "bitcoin": 4,
    "ethereum": 6,
    "cardano": 9,
    "solana": 8,
    "dogecoin": 3
}

COINGECKO_MARKETS_URL = "https://api.coingecko.com/api/v3/coins/markets"
COINGECKO_SIMPLE_PRICE_URL = "https://api.coingecko.com/api/v3/simple/price"

def fetch_crypto_data(vs_currency: str = "usd", per_page: int = 100, page: int = 1):
    params = {
        "vs_currency": vs_currency,
        "order": "market_cap_desc",
        "per_page": per_page,
        "page": page,
        "price_change_percentage": "24h",
    }
    try:
        r = requests.get(COINGECKO_MARKETS_URL, params=params, timeout=12)
        r.raise_for_status()
        data = r.json()
    except requests.RequestException:
        # Return empty list on API failure so the chat can still reply
        data = []
    for coin in data:
        coin["sustainability_score"] = sustainability_scores.get(coin.get("id", ""), 5)
    return data

def fetch_simple_prices(ids, vs_currencies):
    params = {
        "ids": ",".join(ids),
        "vs_currencies": ",".join(vs_currencies),
    }
    try:
        r = requests.get(COINGECKO_SIMPLE_PRICE_URL, params=params, timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.RequestException:
        return {}

@app.route("/chat", methods=["POST"])
def chat():
    user_query = request.json.get("message", "").lower()
    tokens = word_tokenize(user_query)
    vs_currency = "usd"
    data = fetch_crypto_data(vs_currency=vs_currency)

    # If data fetch failed, provide a graceful fallback
    if not data:
        response = "I can't reach market data right now, but I can still chat about crypto trends and sustainability! Try asking: 'which coin is trending?' or 'which coin is eco-friendly?'"
    # Specific coin price queries (e.g., "price of bitcoin")
    elif any(word in tokens for word in ["price", "cost", "how", "much"]):
        coin_ids = {c.get("id", ""): c for c in data}
        mentioned = [cid for cid in coin_ids.keys() if cid and cid in user_query]
        if mentioned:
            cid = mentioned[0]
            c = coin_ids[cid]
            price = c.get("current_price")
            change = c.get("price_change_percentage_24h")
            response = f"{c.get('name')} price is {price} {vs_currency.upper()} (24h: {round(change,2) if change is not None else 'n/a'}%)."
        else:
            response = "Tell me the coin name, e.g., 'price of bitcoin'."
    # Sustainability advice
    elif any(word in tokens for word in ["sustainable", "eco", "green"]):
        best = max(data, key=lambda x: x["sustainability_score"])
        response = f"🌱 {best['name']} looks eco-friendly with a score of {best['sustainability_score']}/10."
    # Profitability advice
    elif any(word in tokens for word in ["trending", "profitable", "rising", "best"]):
        rising = [c for c in data if c.get("price_change_percentage_24h", 0) > 0]
        if rising:
            top = max(rising, key=lambda x: x["market_cap"])
            response = f"🚀 {top['name']} is trending up {round(top['price_change_percentage_24h'],2)}% today."
        else:
            response = "🤔 No major coins are trending up right now."
    else:
        response = "I’m still learning, but I can guide you on trending or sustainable coins! 🌱🚀"

    # Add disclaimer
    response += "\n⚠️ Remember: Crypto is risky—always do your own research!"
    return jsonify({"response": response})

@app.route("/markets", methods=["GET"])
def markets():
    vs_currency = request.args.get("vs_currency", "usd").lower()
    per_page = int(request.args.get("per_page", 100))
    page = int(request.args.get("page", 1))
    data = fetch_crypto_data(vs_currency=vs_currency, per_page=per_page, page=page)
    simplified = [
        {
            "id": c.get("id"),
            "symbol": c.get("symbol"),
            "name": c.get("name"),
            "current_price": c.get("current_price"),
            "market_cap": c.get("market_cap"),
            "market_cap_rank": c.get("market_cap_rank"),
            "price_change_percentage_24h": c.get("price_change_percentage_24h"),
        }
        for c in data
    ]
    return jsonify({"vs_currency": vs_currency, "data": simplified})

@app.route("/rates", methods=["GET"])
def rates():
    ids = [
        "bitcoin", "ethereum", "cardano", "solana", "dogecoin",
        "ripple", "litecoin", "polkadot", "chainlink", "tron",
    ]
    vs = request.args.get("vs", "usd,eur").lower().split(",")
    prices = fetch_simple_prices(ids, vs)
    return jsonify({"prices": prices, "vs": vs})

@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200

if __name__ == "__main__":
    # Ensure NLTK data is present (idempotent if already downloaded)
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt')

    # Bind to all interfaces for Docker networking
    app.run(host="0.0.0.0", port=5000, debug=True)
