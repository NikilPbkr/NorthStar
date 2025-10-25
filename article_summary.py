from newspaper import Article


def scrape_articles(article_urls):
    """
    Scrapes article content from a list of URLs using newspaper3k.
    
    Args:
        article_urls (list): List of article URLs to scrape
    
    Returns:
        list: Array of scraped article data
    """
    articles_data = []
    
    for i, url in enumerate(article_urls, 1):
        print(f"Scraping {i}/{len(article_urls)}: {url}")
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
    
    print(f"\nScraped {len(articles_data)} articles")
    return articles_data


# Test the functions if run directly
if __name__ == "__main__":
    # Example usage with get_urls
    from get_urls import get_urls
    
    article_urls = get_urls('technology')  # Replace with your keyphrase
    print(f"Found {len(article_urls)} URLs")
    
    # Scrape articles and store in variable
    articles = scrape_articles(article_urls)
    print(f"Articles stored in variable: {len(articles)} items")
