from newspaper import Article
import json


def extract_urls(json_file_path):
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


def scrape_articles(json_file_path, output_file=None):
    """
    Scrapes article content from URLs in a JSON file using newspaper3k.
    
    Args:
        json_file_path (str): Path to the JSON file with URLs
        output_file (str, optional): Path to save scraped articles as JSON
    
    Returns:
        list: Array of scraped article data
    """
    urls = extract_urls(json_file_path)
    articles_data = []
    
    for i, url in enumerate(urls, 1):
        print(f"Scraping {i}/{len(urls)}: {url}")
        try:
            article = Article(url)
            article.download()
            article.parse()
            
            articles_data.append({
                'url': url,
                'title': article.title,
                'authors': article.authors,
                'publish_date': str(article.publish_date) if article.publish_date else None,
                'text': article.text,
                'top_image': article.top_image,
                'summary': article.meta_description
            })
            
        except Exception as e:
            print(f"Error scraping {url}: {e}")
            articles_data.append({'url': url, 'error': str(e)})
    
    if output_file:
        with open(output_file, 'w') as f:
            json.dump(articles_data, f, indent=2)
        print(f"\nSaved {len(articles_data)} articles to {output_file}")
    
    return articles_data


# Test the functions if run directly
if __name__ == "__main__":
    # Example usage
    urls = extract_urls('message.json')
    print(f"Found {len(urls)} URLs")
    
    # Uncomment to test scraping:
    # articles = scrape_articles('message.json', 'scraped_articles.json')
