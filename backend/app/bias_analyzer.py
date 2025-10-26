import os
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any

from dotenv import load_dotenv
import os
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from pydantic import BaseModel, Field, validator
from langchain_core.output_parsers import PydanticOutputParser

# --- Load Environment Variables ---
# Make sure your OPENAI_API_KEY is in your .env file
load_dotenv()

# --- 1. Define the Structured Output for Bias ---
class BiasReport(BaseModel):
    bias_label: str = Field(description="A concise bias label (e.g., 'Strongly Left', 'Center', 'Right-Leaning')")
    score: float = Field(description="A numerical bias score from -1.0 (Strongly Left) to 1.0 (Strongly Right)")
    justification: str = Field(description="A brief explanation for the score, citing specific language or omissions.")

    @validator('score')
    def score_must_be_in_range(cls, v):
        if not -1.0 <= v <= 1.0:
            raise ValueError('Score must be between -1.0 and 1.0')
        return v

# --- 2. Article Scraping (Helper Function) ---
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64 x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36'
}

def _scrape_article_content(url: str) -> str | None:
    """
    Fetches and extracts the main text content (from <p> tags) of a given URL.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        paragraphs = soup.find_all('p')
        if not paragraphs:
            print(f"Warning: No <p> tags found for {url}. Scraping failed.")
            return None
            
        article_text = " ".join([p.get_text(strip=True) for p in paragraphs])
        if len(article_text) < 500:
            print(f"Warning: Scraped text for {url} is very short. May be an error page.")
            return None
            
        return article_text
    except requests.exceptions.RequestException as e:
        print(f"Error scraping {url}: {e}")
        return None

# --- 3. LangChain Setup ---
api_key = os.getenv("OPENAI_API_KEY")
llm = ChatOpenAI(model="gpt-4o", temperature=0.0, openai_api_key=api_key)

# Chain 1: Individual Article Bias Analyzer
bias_parser = PydanticOutputParser(pydantic_object=BiasReport)

bias_prompt_template = """
You are an expert, impartial news bias analyzer. Your task is to analyze the
following news article and provide a neutral, objective assessment of its bias.

Focus on:
- Loaded Language: Use of emotionally charged words.
- Framing: How the story is presented.
- Omissions: What key facts or perspectives are missing?
- Source Sourcing: How are sources (e.t., "an expert" vs. "a far-right critic") described?

{format_instructions}

--- Article Content ---
{article_text}
--- End of Article ---
"""

bias_prompt = ChatPromptTemplate.from_template(
    bias_prompt_template,
    partial_variables={"format_instructions": bias_parser.get_format_instructions()}
)

bias_analysis_chain = bias_prompt | llm | bias_parser

# Chain 2: Cross-Referencer and Unbiased Summarizer
summary_prompt_template = """
You are a master investigative journalist and editor. Your job is to create a single,
unbiased, and factual summary from multiple, potentially biased sources.

I will provide {num_articles} different articles about the same event.

Your tasks are:
1.  Read all articles to understand the core event.
2.  Identify the key facts that are consistent across all or most articles.
3.  Identify claims, facts, or narratives that are unique to only one or two sources.
4.  Synthesize ONLY the consistent, cross-verified facts into a single, neutral summary.
5.  Do NOT include opinions, speculation, or emotionally loaded language from the sources.
6.  The summary should be concise and easy to read.

--- Articles ---
{formatted_articles}
--- End of Articles ---

Provide your final, unbiased summary below:
"""

summary_prompt = ChatPromptTemplate.from_template(summary_prompt_template)

unbiased_summary_chain = summary_prompt | llm | StrOutputParser()


def analyze_urls(urls: List[str]) -> Dict[str, Any]:
    """
    Scrape, analyze, and summarize a list of article URLs.
    """
    print(f"Starting analysis for {len(urls)} URLs...")
    
    individual_reports = []
    article_texts = []
    scraped_urls = []

    for url in urls:
        print(f"Scraping: {url}")
        text = _scrape_article_content(url)
        
        if text:
            print(f"Analyzing: {url} (Text length: {len(text)})")
            try:
                report = bias_analysis_chain.invoke({"article_text": text})
                report_dict = report.dict()
                report_dict['url'] = url
                individual_reports.append(report_dict)
                article_texts.append(text)
                scraped_urls.append(url)
                print(f"Success for {url}. Score: {report.score}")
            except Exception as e:
                print(f"Error analyzing {url} with LLM: {e}")
        else:
            print(f"Skipping {url} due to scraping failure.")
            
    if not article_texts:
        return {"error": "Could not scrape or analyze any of the provided articles."}

    print(f"Creating final summary from {len(article_texts)} successfully scraped articles.")
    
    formatted_articles = ""
    for i, text in enumerate(article_texts):
        formatted_articles += f"--- Article {i+1} (from {scraped_urls[i]}) ---\n{text}\n\n"
        
    try:
        summary = unbiased_summary_chain.invoke({
            "num_articles": len(article_texts),
            "formatted_articles": formatted_articles
        })
        
        return {
            "unbiased_summary": summary,
            "individual_reports": individual_reports
        }
    except Exception as e:
        return {"error": f"Failed to generate final summary: {e}"}

if __name__ == "__main__":
    print("--- NorthStar Bias Analyzer (Terminal Mode) ---")
    print("Enter at least 2 article URLs on the same topic to analyze.")
    print("Press [Enter] with no URL to finish and start analysis.")
    
    urls = []
    while True:
        url = input(f"Article URL {len(urls) + 1}: ").strip()
        if not url:
            break
        urls.append(url)
        
    if len(urls) < 2:
        print("Analysis cancelled. You must provide at least two URLs.")
    else:
        results = analyze_urls(urls)
        if "unbiased_summary" in results:
            print("\n=== UNBIASED SUMMARY ===\n")
            print(results["unbiased_summary"]) 
        else:
            print(results.get("error", "Could not generate summary."))
