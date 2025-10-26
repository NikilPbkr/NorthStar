from flask import Flask, request, jsonify
from flask_cors import CORS

from news_scraper import scrape_top_stories

app = Flask(__name__)
CORS(app)


@app.get("/api/stories")
def get_stories():
    category = request.args.get("category")
    try:
        limit = int(request.args.get("limit", 15))
    except Exception:
        limit = 15

    # scrape_top_stories currently uses a hardcoded limit (set in the scraper).
    # We'll call it and then slice to 'limit' to be safe.
    titles = scrape_top_stories(category=category)
    if not isinstance(titles, list):
        return jsonify({"stories": []})

    return jsonify({"stories": titles[:limit]})


if __name__ == "__main__":
    # Use 5050 if 5000 is occupied
    import os
    port = int(os.environ.get("PORT", "5000"))
    try:
        app.run(host="0.0.0.0", port=port, debug=True)
    except OSError:
        app.run(host="0.0.0.0", port=5050, debug=True)
