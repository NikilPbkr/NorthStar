import requests
from bs4 import BeautifulSoup
import json

def scrape_top_5_stories():
    """
    Scrapes the top 5 trending news headlines from Bing News.
    
    Returns:
        list: A list of strings (the headlines).
              Returns an empty list if scraping fails.
    """
    
    # The URL we are scraping
    URL = "https://www.bing.com/news"
    
    # --- THIS IS THE MOST IMPORTANT PART ---
    # This header "disguises" our script as a real browser.
    # Without this, many sites will block us.
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36'
    }
    
    print(f"Attempting to fetch news from {URL}...")

    try:
        # 1. Download the HTML page
        response = requests.get(URL, headers=HEADERS, timeout=10)
        
        # Raise an error if we got a bad response (e.g., 404, 503)
        response.raise_for_status()
        
        print("Successfully fetched HTML.")

        # 2. Parse the HTML with BeautifulSoup
        # 'html.parser' is a built-in Python parser
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 3. Find the headline elements
        # I found this class by right-clicking a headline on
        # bing.com/news and clicking "Inspect".
        # This is the "fragile" part that might break one day.
        headline_tags = soup.find_all('a', class_='title', limit=5)
        
        if not headline_tags:
            print("Could not find any headlines. The website's HTML may have changed.")
            return []

        # 4. Extract the text from each headline
        story_data = []
        for i, tag in enumerate(headline_tags):
            title = tag.get_text(strip=True)
            story_data.append(title)

        return story_data

    except requests.exceptions.RequestException as e:
        print(f"Error: Failed to retrieve the webpage. {e}")
        return []
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return []

# This block lets us run the file directly to test it
if __name__ == "__main__":
    top_stories = scrape_top_5_stories()
    
    if top_stories:
        print("\n--- Top 5 Trending Headlines Found ---")
        # Print each title on a new line
        for i, title in enumerate(top_stories):
            print(f"{i+1}: {title}")
    else:
        print("\n--- No stories found. ---")

