import requests
import os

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
    data = response.json()
    for i, article in enumerate(data["articles"], 1):
        print(f"{i}. {article['title']}")
        print(f"   Source: {article['source']['name']}")
        print(f"   URL: {article['url']}\n")


# Get top five headlines for a specific topic
def top_five_specific_topic(topic):
    url = "https://newsapi.org/v2/everything"
    params = {
        "country": "us",   # US headlines
        "q": topic,         # specific topic keyword
        "language": "en",   # English results
        "pageSize": 5,      # limit to 5 headlines
        "sortBy": "relevancy",
        "apiKey": os.getenv("NEWSAPI_KEY")
    }

    response = requests.get(url, params=params)
    data = response.json()
    for i, article in enumerate(data["articles"], 1):
        print(f"{i}. {article['title']}")
        print(f"   Source: {article['source']['name']}")
        print(f"   URL: {article['url']}\n")