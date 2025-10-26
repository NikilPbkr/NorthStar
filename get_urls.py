"""
Single API call to get all articles from the past week in English.
Makes one optimized call with maximum page size to get as many articles as possible.
"""

import json
import os
from dotenv import load_dotenv
import requests
from datetime import datetime, timedelta
from urllib.parse import urlparse

load_dotenv()

def get_past_week_news(api_key, keyphrase):
    """
    Get all articles from the past week in English with a single API call.
    Uses maximum page size (100) to get as many articles as possible in one call.
    """
    # Calculate date range for past week
    end_date = datetime.now()
    start_date = end_date - timedelta(days=7)

    # Format dates for NewsAPI (YYYY-MM-DD)
    from_date = start_date.strftime("%Y-%m-%d")
    to_date = end_date.strftime("%Y-%m-%d")

    # Single API call with maximum parameters
    url = "https://newsapi.org/v2/everything"
    headers = {"X-API-Key": api_key}

    # Parameters for maximum coverage in single call
    params = {
        "q": keyphrase,            # Keyphrase search term parameter
        "language": "en",          # English
        "from": from_date,         # Start date (7 days ago)
        "to": to_date,             # End date (today)
        "sortBy": "publishedAt",   # Publication date
        "pageSize": 100,           # Maximum articles per page
        "page": 1                  # First page only
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=30)

        if response.status_code == 200:
            data = response.json()

            # Add metadata about the request
            data["request_info"] = {
                "date_range": f"{from_date} to {to_date}",
                "total_days": 7,
                "language": "en",
                "sort_by": "publishedAt",
                "page_size": 100,
                "page": 1,  # fix: this call fetched page 1
                "api_calls_used": 1,
                "timestamp": datetime.now().isoformat()
            }

            return data
        else:
            return {
                "error": f"HTTP {response.status_code}",
                "message": response.text,
                "request_info": {
                    "date_range": f"{from_date} to {to_date}",
                    "api_calls_used": 1,
                    "timestamp": datetime.now().isoformat()
                }
            }

    except Exception as e:
        return {
            "error": str(e),
            "request_info": {
                "date_range": f"{from_date} to {to_date}",
                "api_calls_used": 1,
                "timestamp": datetime.now().isoformat()
            }
        }

# -----------------------------------------------------------------------------
def extract_urls(data):
    """
    From the NewsAPI-like JSON `data`, return a list of unique, valid article URLs.
    Deduplicates while preserving original order.
    """
    urls = []
    articles = data.get("articles", []) if isinstance(data, dict) else []
    for a in articles:
        if not isinstance(a, dict):
            continue
        u = a.get("url")
        if not u:
            continue
        parsed = urlparse(u)
        if parsed.scheme in ("http", "https") and parsed.netloc:
            urls.append(u)

    # Deduplicate while preserving order
    seen = set()
    deduped = []
    for u in urls:
        if u not in seen:
            seen.add(u)
            deduped.append(u)

    # print(deduped)

    return deduped

# ----------------------------------- MAIN ----------------------------------------

def get_urls(keyphrase):
    # Use NEWSAPI_KEY per project env convention
    API_KEY = os.getenv("NEWSAPI_KEY")

    # Get the data with single call
    data = get_past_week_news(API_KEY, keyphrase)

    if "error" in data:
        print(f"❌ Error: {data['error']}")
        if "message" in data:
            print(f"Message: {data['message']}")
        return

    # >>> NEW: extract URLs into an array (list)
    article_urls = extract_urls(data)
    
    return article_urls
