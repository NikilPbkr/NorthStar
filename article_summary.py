from typing import List

from newspaper import Article
from check_relevance import check_relevance

article_urls = ["https://www.nytimes.com/2025/10/25/opinion/trump-white-house-demolition-ballroom.html",
"https://www.washingtonpost.com/politics/2025/10/25/trump-white-house-ballroom-east-wing/",
"https://abcnews.go.com/Politics/trump-white-house-ballroom-after-officials/story?id=126843455",
"https://www.hindustantimes.com/world-news/us-news/trump-ballroom-to-be-named-after-charlie-kirk-buzz-rises-as-potus-gives-major-hint-about-white-house-east-wing-plans-101761421421616.html",
"https://www.cbsnews.com/news/trump-ballroom-donors-white-house-stand-to-gain/",
"https://www.theguardian.com/us-news/2025/oct/25/what-is-the-white-house-east-wing-and-why-has-it-been-torn-down-in-trumps-renovation-plans",
"https://www.reuters.com/world/us/bulldozer-ballroom-trump-makes-his-mark-white-house-2025-10-25/",
"https://www.foxnews.com/politics/trump-admin-accuses-hillary-clinton-stealing-white-house-furniture-former-first-lady-slams-ballroom-plan",
"https://www.fox5dc.com/news/donald-trump-sued-east-wing-demolition",
"https://www.bbc.com/news/live/cgmx8pwvgz0t"]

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


def _extract_summary_from_url(url: str) -> str:
    """Return a short summary-like string for the article at url.

    Prefers the page's meta description; falls back to the first part of the body text.
    Returns an empty string on failure.
    """
    try:
        article = Article(url)
        article.download()
        article.parse()
        # Prefer meta_description; fallback to snippet of main text
        summary = (article.meta_description or "").strip()
        if not summary:
            text = (article.text or "").strip()
            summary = text[:500]  # simple fallback snippet
        return summary or ""
    except Exception:
        return ""


def filter_relevant_urls_by_summary(
    target_summary: str,
    article_urls: List[str],
    *,
    threshold: float = 0.7,
    limit: int = 4,
) -> List[str]:
    """
    Iterate candidate URLs, extract a brief summary for each, and use `check_relevance`
    to decide if it's relevant to the given target_summary. Return up to `limit` URLs.

    Args:
        target_summary: The reference summary (e.g., of the selected article)
        article_urls: Candidate article URLs to evaluate
        threshold: Relevance threshold in [0,1] (score >= threshold => relevant)
        limit: Maximum number of relevant URLs to return (default 4)

    Returns:
        List[str]: Up to `limit` URLs deemed relevant
    """
    relevant: List[str] = []
    if not isinstance(target_summary, str) or not target_summary.strip():
        return relevant

    for url in article_urls:
        if len(relevant) >= limit:
            break
        candidate_summary = _extract_summary_from_url(url)
        if not candidate_summary:
            continue
        if check_relevance(target_summary, candidate_summary, threshold=threshold):
            relevant.append(url)

    return relevant


if __name__ == "__main__":
    # Use the hardcoded URLs at the top of the file
    target = "Trump plans White House East Wing renovation with new ballroom"
    
    print(f"Checking {len(article_urls)} URLs for relevance...")
    print(f"Target summary: {target}\n")
    
    relevant = filter_relevant_urls_by_summary(target, article_urls, limit=4)
    
    print(f"\nFound {len(relevant)} relevant URLs:")
    for i, url in enumerate(relevant, 1):
        print(f"{i}. {url}")
