import os
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from pydantic import BaseModel, Field, validator
from langchain_core.output_parsers import PydanticOutputParser

# --- Load Environment Variables ---
# Make sure your OPENAI_API_KEY is in your .env file
load_dotenv()

# --- 1. Define the Structured Output for Bias ---
# We want more than a string, so we'll use a Pydantic parser.
# This forces the LLM to return JSON in this exact format.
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
# This is a simple scraper to get text from a URL.
# NOTE: This is a basic scraper and will fail on complex, JS-heavy sites.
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
        
        # A common heuristic: join all paragraph text.
        # This is not perfect but works for many simple news sites.
        paragraphs = soup.find_all('p')
        if not paragraphs:
            print(f"Warning: No <p> tags found for {url}. Scraping failed.")
            return None
            
        article_text = " ".join([p.get_text(strip=True) for p in paragraphs])
        
        # A quick filter for error pages or consent popups
        if len(article_text) < 500:
            print(f"Warning: Scraped text for {url} is very short. May be an error page.")
            return None
            
        return article_text
    except requests.exceptions.RequestException as e:
        print(f"Error scraping {url}: {e}")
        return None

# --- 3. LangChain Setup ---

# Initialize the LLM
# We use temperature=0.0 for analytical, deterministic tasks.
# Using a powerful model like gpt-4o is recommended for this complex task.
llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.0)

# --- Chain 1: Individual Article Bias Analyzer ---
bias_parser = PydanticOutputParser(pydantic_object=BiasReport)

bias_prompt_template = """
You are an expert, impartial news bias analyzer. Your task is to analyze the
following news article and provide a neutral, objective assessment of its bias.

Focus on:
- **Loaded Language:** Use of emotionally charged words.
- **Framing:** How the story is presented.
- **Omissions:** What key facts or perspectives are missing?
- **Source Sourcing:** How are sources (e.t., "an expert" vs. "a far-right critic") described?

{format_instructions}

--- Article Content ---
{article_text}
--- End of Article ---
"""

bias_prompt = ChatPromptTemplate.from_template(
    bias_prompt_template,
    partial_variables={"format_instructions": bias_parser.get_format_instructions()}
)

# This chain will take text and output a BiasReport object
bias_analysis_chain = bias_prompt | llm | bias_parser

# --- Chain 2: Cross-Referencer and Unbiased Summarizer ---
summary_prompt_template = """
You are a master investigative journalist and editor. Your job is to create a single,
unbiased, and factual summary from multiple, potentially biased sources.

I will provide {num_articles} different articles about the same event.

Your tasks are:
1.  Read all articles to understand the core event.
2.  Identify the key facts that are consistent across *all* or *most* articles.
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

# This chain will take the formatted text and output a simple string
unbiased_summary_chain = summary_prompt | llm | StrOutputParser()


# --- 4. Main Function (to be called by your Flask API) ---

def analyze_urls(urls: List[str]) -> Dict[str, Any]:
    """
    Main function to scrape, analyze, and summarize a list of article URLs.
    
    Args:
        urls: A list of 4 (or more) URLs to analyze.
        
    Returns:
        A dictionary containing the final summary and individual reports.
    """
    print(f"Starting analysis for {len(urls)} URLs...")
    
    individual_reports = []
    article_texts = []
    scraped_urls = []

    # --- Step 1 & 2: Scrape and Analyze Each Article ---
    for url in urls:
        print(f"Scraping: {url}")
        text = _scrape_article_content(url)
        
        if text:
            print(f"Analyzing: {url} (Text length: {len(text)})")
            try:
                # Run the first chain
                report = bias_analysis_chain.invoke({"article_text": text})
                
                # Store results
                report_dict = report.dict()
                report_dict['url'] = url # Add the URL to the report
                individual_reports.append(report_dict)
                article_texts.append(text)
                scraped_urls.append(url)
                print(f"Success for {url}. Score: {report.score}")
            except Exception as e:
                print(f"Error analyzing {url} with LLM: {e}")
        else:
            print(f"Skipping {url} due to scraping failure.")
            
    # --- Step 3: Cross-Reference and Summarize ---
    if not article_texts:
        print("No articles could be scraped. Aborting summary.")
        return {"error": "Could not scrape or analyze any of the provided articles."}

    print(f"Creating final summary from {len(article_texts)} successfully scraped articles.")
    
    # Format the articles for the final prompt
    formatted_articles = ""
    for i, text in enumerate(article_texts):
        formatted_articles += f"--- Article {i+1} (from {scraped_urls[i]}) ---\n{text}\n\n"
        
    try:
        # Run the second chain
        summary = unbiased_summary_chain.invoke({
            "num_articles": len(article_texts),
            "formatted_articles": formatted_articles
        })
        
        print("Successfully generated summary.")
        
        # Return the final, combined result
        return {
            "unbiased_summary": summary,
            "individual_reports": individual_reports
        }
    except Exception as e:
        print(f"Error generating final summary: {e}")
        return {"error": f"Failed to generate final summary: {e}"}

# --- Example of how to run this file ---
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
        print(f"\n--- Analyzing {len(urls)} URLs... ---")
        # Run the main analysis function
        results = analyze_urls(urls)
        
        # --- Pretty-print the results ---
        
        print("\n" + "="*50)
        print("    UNBIASED SUMMARY")
        print("="*50)
        if "unbiased_summary" in results:
            # Print the summary with wrapped text for readability
            from textwrap import wrap
            summary_lines = wrap(results["unbiased_summary"], 80)
            for line in summary_lines:
                print(line)
        else:
            print(f"Error: {results.get('error', 'Could not generate summary.')}")

        print("\n" + "="*50)
        print("    INDIVIDUAL ARTICLE BIAS REPORTS")
        print("="*50)
        if "individual_reports" in results and results["individual_reports"]:
            for report in results["individual_reports"]:
                print(f"\n--- Report for: {report['url']} ---")
                print(f"    Bias:  {report['bias_label']} (Score: {report['score']})")
                
                # Wrap justification text
                from textwrap import wrap
                justification_lines = wrap(report['justification'], 75)
                print(f"    Justification: {justification_lines[0]}")
                for line in justification_lines[1:]:
                    print(f"                   {line}")
        else:
             print("No individual reports were generated.")
        
        print("\n--- Analysis Complete ---")

