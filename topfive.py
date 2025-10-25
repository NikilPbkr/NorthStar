# ...existing code...
import requests
import os
import json

# Get top five general headlines
def top_five_general():
    url = "https://newsapi.org/v2/top-headlines"
    params = {
        "country": "us",   # US headlines
        "language": "en",   # English results
        "pageSize": 5,      # limit to 5 headlines
        "apiKey": os.getenv("NEWSAPI_KEY")
    }

    response = requests.get(url, params=params)
    response.raise_for_status()
    data = response.json()
    for i, article in enumerate(data.get("articles", []), 1):
        print(f"{i}. {article.get('title')}")
        print(f"   Source: {article.get('source', {}).get('name')}")
        print(f"   URL: {article.get('url')}\n")

# Get top five headlines for a specific topic
def top_five_specific_topic(topic):
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": topic,         # specific topic keyword
        "language": "en",   # English results
        "pageSize": 5,      # limit to 5 headlines
        "sortBy": "relevancy",
        "apiKey": os.getenv("NEWSAPI_KEY")
    }

    response = requests.get(url, params=params)
    response.raise_for_status()
    data = response.json()
    for i, article in enumerate(data.get("articles", []), 1):
        print(f"{i}. {article.get('title')}")
        print(f"   Source: {article.get('source', {}).get('name')}")
        print(f"   URL: {article.get('url')}\n")
# ...existing code...