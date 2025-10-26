import requests
from bs4 import BeautifulSoup
import json

# --- Constants ---
# This header "disguises" our script as a real browser.
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64 x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36'
}
BASE_URL = "https://www.bing.com/news"

# --- Cache ---
# This dictionary will store the discovered category links (e.g., "politics": "https://bing.com/news/...")
# We fill this once so we don't scrape the homepage every time.
CATEGORY_LINKS = {}


def _discover_and_cache_categories():
    """
    Internal function to scrape the homepage nav bar, discover category links,
    and cache them in the CATEGORY_LINKS dictionary.
    Has a fallback in case the nav bar HTML changes.
    """
    global CATEGORY_LINKS
    # If cache is already full, don't do anything.
    if CATEGORY_LINKS:
        return True

    print("--- Discovering categories from Bing News homepage... ---")
    
    try:
        # 1. Scrape the homepage
        response = requests.get(BASE_URL, headers=HEADERS, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 2. Find the navigation bar links
        # This selector targets the left-hand navigation menu
        nav_links = soup.select('div#left-rail ul[role="navigation"] li a')

        if not nav_links:
            # If we't find the nav bar, trigger the fallback.
            raise Exception("Could not find navigation bar. Using fallback list.")

        # 3. Build the cache
        for link in nav_links:
            name = link.get_text(strip=True).lower()
            href = link.get('href')
            
            if not name or not href:
                continue
            
            # Make sure the URL is absolute
            if href.startswith('/'):
                href = "https://www.bing.com" + href
            
            CATEGORY_LINKS[name] = href
        
        print(f"Successfully discovered categories: {list(CATEGORY_LINKS.keys())}")
        return True

    except Exception as e:
        # --- Fallback Logic ---
        # If discovery fails, use the manual list of categories you provided.
        print(f"Warning: Category discovery failed ({e}). Using manual fallback list.")
        
        # List of known categories (from user's query)
        manual_categories = ["sports", "us", "world", "science", "technology", "entertainment", "politics"]
        
        CATEGORY_LINKS["top stories"] = BASE_URL
        for cat in manual_categories:
            cap_cat = cat.capitalize()
            # Use the URL structure we know works
            url = f"{BASE_URL}/search?q={cap_cat}&nvaug=%5bNewsVertical+Category%3d%22rt_{cap_cat}%22%5d&FORM=NSBABR"
            CATEGORY_LINKS[cat] = url
        
        print(f"Using fallback categories: {list(CATEGORY_LINKS.keys())}")
        return True


def scrape_top_stories(category=None):
    """
    Scrapes the top 5 trending news headlines from Bing News,
    optionally from a specific category.
    
    Args:
        category (str, optional): The category to scrape (e.g., "politics", 
                                  "sports", "technology"). 
                                  Defaults to None (top stories).

    Returns:
        list: A list of strings (the headlines).
              Returns an empty list if scraping fails.
    """
    
    global CATEGORY_LINKS
    # Run the discovery/cache function. If it's already run, this will be instant.
    if not CATEGORY_LINKS:
        _discover_and_cache_categories()

    URL = BASE_URL
    is_homepage = True # Default flag
    
    # Build the final URL based on the category
    if category:
        # Basic sanitization
        category = category.strip().lower()
        if category == "top stories" or category == "":
            URL = BASE_URL
            is_homepage = True
        elif category in CATEGORY_LINKS:
            URL = CATEGORY_LINKS[category]
            is_homepage = False # This is a category page
        else:
            print(f"Error: Category '{category}' not found.")
            print(f"Available categories are: {list(CATEGORY_LINKS.keys())}")
            return []
    else:
        URL = BASE_URL
        is_homepage = True
    
    print(f"Attempting to fetch news from {URL}...")

    try:
        # 1. Download the HTML page
        response = requests.get(URL, headers=HEADERS, timeout=10)
        response.raise_for_status()
        print("Successfully fetched HTML.")

        # 2. Parse the HTML with BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 3. Find the headline elements
        story_data = []

        # --- THIS IS THE FIX ---
        # The HTML is different on the homepage vs. category pages.
        # We need to check which one we're on and use the correct selector.
        
        if is_homepage:
            # Homepage uses <a class="title">...</a>
            print("Parsing homepage HTML structure (looking for 'a.title')...")
            headline_tags = soup.find_all('a', class_='title', limit=15)
            
            if not headline_tags:
                print("Could not find any 'a.title' tags on the homepage.")
                return []
                
            # 4. Extract the text from each headline
            for i, tag in enumerate(headline_tags):
                title = tag.get_text(strip=True)
                story_data.append(title)
        else:
            # Category pages use <div class="na_t news_title" title="...">...</div>
            # This is based on the new HTML snippet provided.
            print("Parsing category page HTML structure (looking for 'div.na_t.news_title')...")
            headline_tags = soup.find_all('div', class_='na_t news_title', limit=15)
            
            if not headline_tags:
                print("Could not find any 'div.na_t news_title' tags on the category page.")
                return []

            # 4. Extract the text from the 'title' attribute
            for i, tag in enumerate(headline_tags):
                if 'title' in tag.attrs:
                    title = tag['title'].strip()
                    story_data.append(title)
                else:
                    # Fallback if 'title' attribute is missing, get inner text
                    title = tag.get_text(strip=True)
                    if title:
                        story_data.append(title)
        
        if not story_data:
            print("Could not extract any headline text from the found tags.")
            return []

        return story_data

    except requests.exceptions.RequestException as e:
        print(f"Error: Failed to retrieve the webpage. {e}")
        return []
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return []

# This block lets us run the file directly to test it
if __name__ == "__main__":
    
    # 1. Ask the user for input
    category_input = input("Enter a category (e.g., politics, sports) or press Enter for Top Stories: ").strip()

    print("\n" + "="*30 + "\n")

    # 2. Call the function based on the input
    if category_input == "":
        print("--- Fetching Top Stories (default) ---")
        stories = scrape_top_stories()
        category_name = "Top Stories"
    else:
        print(f"--- Fetching '{category_input}' Category ---")
        stories = scrape_top_stories(category=category_input)
        category_name = category_input.capitalize()

    # 3. Display the results
    if stories:
        print(f"\n--- Top 5 '{category_name}' Headlines Found ---")
        for i, title in enumerate(stories):
            print(f"{i+1}: {title}")
    else:
        print(f"\n--- No '{category_name}' stories found. ---")
        print("This could be. because the category doesn't exist or the website's HTML changed.")

