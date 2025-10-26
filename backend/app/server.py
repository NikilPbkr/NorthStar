from flask import Flask, request, jsonify
from flask_cors import CORS

from app.news_scraper import scrape_top_stories
from app.selected_headline import run_pipeline

app = Flask(__name__)
CORS(app)


@app.get("/api/stories")
def get_stories():
    category = request.args.get("category")
    try:
        limit = int(request.args.get("limit", 15))
    except Exception:
        limit = 15

    titles = scrape_top_stories(category=category)
    if not isinstance(titles, list):
        return jsonify({"stories": []})

    return jsonify({"stories": titles[:limit]})


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", "5000"))
    try:
        app.run(host="0.0.0.0", port=port, debug=True)
    except OSError:
        app.run(host="0.0.0.0", port=5050, debug=True)


@app.post("/api/analyze")
def analyze_headline():
    data = request.get_json(silent=True) or {}
    headline = (data.get("headline") or "").strip()
    if not headline:
        return jsonify({"error": "Missing 'headline'"}), 400

    try:
        result = run_pipeline(headline)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
