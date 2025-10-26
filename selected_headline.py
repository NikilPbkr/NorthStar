from typing import Optional

# Import from the local module for compatibility in the root layout.
# The backend API under backend/app uses app.keyword_generator directly.
from keyword_generator import generate_keywords_from_title


def selected_headline(headline: str) -> str:
	"""
	Given a news headline, return a single 3-word key phrase for searching related coverage.
	Returns an empty string if input is invalid or the generator fails.
	"""
	if not isinstance(headline, str):
		raise TypeError("headline must be a string")
	headline = headline.strip()
	if not headline:
		return ""

	keyphrase = generate_keywords_from_title(headline)
	return keyphrase

# Downstream steps (search, fetch, relevance, summarize) will be orchestrated elsewhere.
