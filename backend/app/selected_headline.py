from typing import Optional, Dict, Any

from app.keyword_generator import generate_keywords_from_title
from app.get_urls import get_urls
from app.article_summary import filter_relevant_urls_by_summary
from app.bias_analyzer import analyze_urls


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

def run_pipeline(headline: str, *, relevance_threshold: float = 0.7, limit: int = 4) -> Dict[str, Any]:
    """
    Full pipeline:
    1) Generate keyphrase from headline
    2) Fetch candidate URLs using the keyphrase
    3) Filter to relevant URLs using quick summary + relevance check (headline as target)
    4) Analyze bias across relevant URLs and produce an unbiased summary

    Returns a dict suitable for API response with keys:
    - keyphrase: str
    - urls: List[str]
    - unbiased_summary: str
    - individual_reports: List[BiasReport-like dicts]
    """
    if not isinstance(headline, str):
        raise TypeError("headline must be a string")
    headline = headline.strip()
    if not headline:
        return {"error": "Empty headline"}

    keyphrase = generate_keywords_from_title(headline)
    if not keyphrase:
        return {"error": "Failed to generate keyphrase"}

    candidates = get_urls(keyphrase) or []
    if not candidates:
        return {"keyphrase": keyphrase, "urls": [], "unbiased_summary": "", "individual_reports": []}

    relevant_urls = filter_relevant_urls_by_summary(
        target_summary=headline,
        article_urls=candidates,
        threshold=relevance_threshold,
        limit=limit,
    )

    if not relevant_urls:
        return {"keyphrase": keyphrase, "urls": [], "unbiased_summary": "", "individual_reports": []}

    analysis = analyze_urls(relevant_urls)
    if isinstance(analysis, dict) and "error" in analysis:
        return {"keyphrase": keyphrase, "urls": relevant_urls, "error": analysis["error"]}

    return {"keyphrase": keyphrase, "urls": relevant_urls, **analysis}

