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


def extract_urls_from_json(json_file_path):
    """
    Reads a JSON file containing webpage data and extracts all URLs into an array.
    
    Args:
        json_file_path (str): Path to the JSON file
    
    Returns:
        list: Array of URLs extracted from the JSON file
    """
    try:
        with open(json_file_path, 'r') as file:
            data = json.load(file)
        
        urls = []
        
        # Handle different JSON structures
        if isinstance(data, list):
            # If data is a list of articles/webpages
            for item in data:
                if isinstance(item, dict) and 'url' in item:
                    urls.append(item['url'])
                elif isinstance(item, str):
                    urls.append(item)
        elif isinstance(data, dict):
            # If data is a dict with an 'articles' key (like NewsAPI response)
            if 'articles' in data:
                for article in data['articles']:
                    if 'url' in article:
                        urls.append(article['url'])
            # If data is a single webpage object
            elif 'url' in data:
                urls.append(data['url'])
        
        return urls
    except (IOError, json.JSONDecodeError):
        return []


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