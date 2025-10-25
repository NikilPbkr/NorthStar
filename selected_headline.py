
from typing import Optional

from keyword_generator import generate_keywords_from_title
from get_urls import get_urls
from article_summary import scrape_articles


def selected_headline(headline: str) -> str:
	
	if not isinstance(headline, str):
		raise TypeError("headline must be a string")
	headline = headline.strip()
	if not headline:
		return ""

	keyphrase = generate_keywords_from_title(headline)
	potential_urls= get_urls(keyphrase)
	display_content = scrape_articles(potential_urls)
	
	
    #within scrape article:
    # iterate through list of urls
	# fetch summaries and call check relevance to see how relevant they are to the original header
	# go until we have 4 relevant articles or exhaust the list
	# bias analysis
    # cross reference actual content and generate final, unbiased summary


# Downstream steps (search, fetch, relevance, summarize) will be implemented elsewhere.
