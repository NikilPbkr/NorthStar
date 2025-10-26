import os
from newspaper import Article
from article_summary import filter_relevant_urls_by_summary

# --- New Imports for LangChain and OpenAI ---
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate  # <-- This line was changed
# ------------------------------------------


# For testing purposes, remove after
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


# --- Pydantic Model for Structured Output ---

class BiasAnalysis(BaseModel):
    """
    A structured representation of a political bias analysis for an article.
    """
    bias_score: float = Field(
        ..., 
        description="Political bias score from -1.0 (strongly left-leaning) to +1.0 (strongly right-leaning). 0.0 is neutral."
    )
    reasoning: str = Field(
        ..., 
        description="A brief explanation for the assigned bias score, citing specific word choices, framing, or omissions from the article."
    )

# --- NEW: Pydantic Model for Unbiased Summary ---
class UnbiasedSummary(BaseModel):
    """A structured, unbiased summary of an event, based on consistent facts."""
    summary: str = Field(
        ...,
        description="A neutral summary containing only facts that are consistently reported across multiple articles."
    )

# --- Bias Analysis Function ---

def analyze_bias(articles_content: dict) -> dict:
    """
    Analyzes a dictionary of article content for political bias using an OpenAI model.

    Args:
        articles_content: A dictionary in the format {title: content}

    Returns:
        A dictionary in the format {title: {'bias_score': float, 'reasoning': str}}
    """
    
    # Check for OpenAI API Key
    if not os.getenv("OPENAI_API_KEY"):
        print("="*50)
        print("ERROR: OPENAI_API_KEY environment variable not set.")
        print("Please set your OpenAI API key to run the bias analysis.")
        print("In your terminal, run: export OPENAI_API_KEY='your_key_here'")
        print("="*50)
        return {} # Return empty dict if no key

    try:
        # Initialize the model. We use a low temperature for more consistent, analytical results.
        model = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
        # Bind the model to our Pydantic structure
        structured_llm = model.with_structured_output(BiasAnalysis)
    except Exception as e:
        print(f"Error initializing OpenAI model: {e}")
        print("Please ensure your API key is valid and has credit.")
        return {}

    # Define the prompt template
    system_prompt = """You are an expert, non-partisan political analyst. 
    Your task is to analyze the provided article for political bias.
    Report your analysis using the specified JSON format.
    The bias score must be on a scale from -1.0 (strongly left-leaning) to +1.0 (strongly right-leaning).
    A score of 0.0 represents a neutral, objective viewpoint.
    Base your reasoning *only* on the text of the article provided. Focus on word choice, framing of events, sources cited, and what information is included or omitted."""

    human_prompt = """Please analyze the following article:

    Title: {title}
    Content: {content}"""

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", human_prompt)
    ])

    # Create the chain
    chain = prompt | structured_llm

    results = {}
    print("\nDEBUG: Analyzing article bias...\n")

    for title, content in articles_content.items():
        # Truncate very long articles to avoid hitting token limits
        # gpt-3.5-turbo's context is ~16k tokens, so ~15k chars is very safe
        max_len = 15000
        if len(content) > max_len:
            print(f"Warning: Article '{title}' is very long. Truncating content for analysis.")
            content_to_analyze = content[:max_len]
        else:
            content_to_analyze = content

        if not content_to_analyze.strip():
            print(f"Skipping article '{title}' due to empty content.")
            results[title] = {"bias_score": None, "reasoning": "Skipped: Article content was empty."}
            continue

        try:
            print(f"Analyzing: {title}")
            # Invoke the chain with the article content
            analysis = chain.invoke({
                "title": title,
                "content": content_to_analyze
            })
            
            # Store the structured result
            results[title] = {
                "bias_score": analysis.bias_score,
                "reasoning": analysis.reasoning
            }
            print(f"  -> Result for {title}: Score {analysis.bias_score}")
        
        except Exception as e:
            print(f"Error analyzing article '{title}': {e}")
            results[title] = {"bias_score": None, "reasoning": f"Analysis failed: {e}"}

    return results


# --- NEW: Unbiased Summary Function ---

def summarize_consistent_facts(articles_content: dict, bias_report: dict) -> str:
    """
    Synthesizes an unbiased summary based on facts consistent across articles,
    using bias scores to weigh information.

    Args:
        articles_content: A dictionary in the format {title: content}
        bias_report: The dictionary output from analyze_bias()

    Returns:
        A string containing the unbiased summary, or an error message.
    """
    
    # 1. API Key Check
    if not os.getenv("OPENAI_API_KEY"):
        # No need to print the big error message again if analyze_bias already did
        if not bias_report: # Check if the bias report is empty (i.e., analyze_bias failed)
             print("="*50)
             print("ERROR: OPENAI_API_KEY environment variable not set.")
             print("="*50)
        return "Error: API key not set. Cannot generate summary."

    # 2. Model Init
    try:
        model = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
        structured_llm = model.with_structured_output(UnbiasedSummary)
    except Exception as e:
        print(f"Error initializing OpenAI model for summary: {e}")
        return f"Error initializing model: {e}"

    # 3. Format Articles for a single prompt
    # We need to combine all articles, but be mindful of the token limit.
    total_max_chars = 30000  # A safe *total* char limit for all combined content
    num_articles = len(articles_content)
    
    if num_articles == 0:
        return "No article content provided to summarize."

    # Divide the total character limit among the articles
    chars_per_article = total_max_chars // num_articles

    formatted_articles = ""
    for i, (title, content) in enumerate(articles_content.items()):
        
        # --- MODIFICATION: Get bias info for this article ---
        bias_info = bias_report.get(title, {})
        score = bias_info.get('bias_score', 'N/A')
        reasoning = bias_info.get('reasoning', 'No analysis available.')
        # --- END MODIFICATION ---

        truncated_content = content
        if len(content) > chars_per_article:
            truncated_content = content[:chars_per_article] + "\n... (article truncated)"
        
        formatted_articles += f"Article {i+1}: {title}\n"
        
        # --- MODIFICATION: Add bias info to the prompt ---
        formatted_articles += f"  BIAS ANALYSIS: Score={score} (from -1.0 Left to +1.0 Right)\n"
        formatted_articles += f"  BIAS REASONING: {reasoning}\n"
        # --- END MODIFICATION ---

        formatted_articles += "---\n"
        formatted_articles += f"{truncated_content}\n"
        formatted_articles += "---\n\n"

    # 4. Prompt Template
    # --- MODIFICATION: Updated system prompt ---
    system_prompt = """You are an expert, non-partisan news editor. 
    Your job is to read multiple articles on the same topic, each provided with a pre-computed political bias score.
    Your task is to synthesize an unbiased summary.
    Your summary MUST only contain facts that are reported consistently across the different articles.
    
    CRITICAL INSTRUCTION: Use the provided bias scores to weigh the information.
    - Facts reported in articles with a bias score close to 0.0 (neutral) are more reliable.
    - Be highly skeptical of claims or "facts" that *only* appear in articles with a high bias score (e.g., > 0.7 or < -0.7).
    
    Do not include opinions, speculation, or information that only appears in one highly biased source.
    Focus on the core event: *what* happened, *where*, *when*, and *who* was involved.
    
    LANGUAGE INSTRUCTION: Your summary must be written in a concise, objective, and neutral tone.
    - AVOID using emotionally charged words, loaded language, or verbs that imply judgment (e.g., "demolished", "slammed", "revealed").
    - STICK to simple, descriptive language (e.g., "removed", "criticized", "stated")."""
    # --- END MODIFICATION ---

    human_prompt = "Please synthesize an unbiased, factual summary based *only* on the consistent information found in the following articles:\n\n{formatted_articles}"

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", human_prompt)
    ])

    # 5. Chain & Invoke
    chain = prompt | structured_llm
    print("\nDEBUG: Generating unbiased summary...\n")
    try:
        analysis = chain.invoke({"formatted_articles": formatted_articles})
        return analysis.summary
    except Exception as e:
        print(f"Error generating summary: {e}")
        return f"Summary generation failed: {e}"


# --- Your Original Scrape Function (Corrected) ---

def scrape_articles(urls):
    scraped_content = {}
    print("DEBUG: Scraping articles...\n")
    for url in urls:
        try:
            article = Article(url)
            article.download()
            article.parse()
            
            # --- FIX ---
            # Use dictionary assignment, not .append()
            scraped_content[article.title] = article.text
            # -----------

            print(f"Scraped article from {url} with title: {article.title}\n")
        except Exception as e:
            print(f"Failed to scrape {url}: {e}\n")

    return scraped_content


if __name__ == "__main__":

    # --- IMPORTANT ---
    # Set your OpenAI API key as an environment variable before running this script.
    # In your terminal (Linux/macOS): export OPENAI_API_KEY='your_key_here'
    # In PowerShell (Windows): $env:OPENAI_API_KEY='your_key_here'
    # -----------------

    target = "Trump's White House East Wing Demolition Sparks Debate"
    filtered_urls = filter_relevant_urls_by_summary(target, article_urls, limit=4)
    
    content = scrape_articles(filtered_urls)
    
    # Check if scraping yielded any content
    if content:
        print(f"\nSuccessfully scraped {len(content)} articles.")
        
        # --- Run the bias analysis ---
        bias_report = analyze_bias(content)
        
        print("\n" + "="*25)
        print("  BIAS ANALYSIS REPORT")
        print("="*25)
        
        for title, analysis in bias_report.items():
            print(f"\nArticle: {title}")
            print(f"  Score: {analysis.get('bias_score', 'N/A')} (Left: -1.0, Neutral: 0.0, Right: +1.0)")
            print(f"  Reasoning: {analysis.get('reasoning', 'No analysis available.')}")
        
        print("\n" + "="*25)
        print("  END OF BIAS REPORT")
        print("="*25)
        
        # --- NEW: Generate the unbiased summary ---
        print("\n" + "="*25)
        print("  UNBIASED SUMMARY")
        print("="*25)
        
        # Generate the summary
        summary = summarize_consistent_facts(content, bias_report) # <-- MODIFIED
        print(summary)
        
        print("\n" + "="*25)
        print("  END OF SUMMARY")
        print("="*25)
        # --- END NEW ---
    
    else:
        print("No relevant articles were scraped. Exiting.")
