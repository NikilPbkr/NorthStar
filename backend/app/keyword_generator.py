import os
import re

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

"""Generate a single 3-word, search-ready key phrase from a headline using LangChain."""

def generate_keywords_from_title(title: str, max_keywords: int = 1) -> str:
    """
    Generate a single, search-ready 3-word key phrase from a news headline using LangChain and OpenAI.
    
    Args:
        title: A single news headline to analyze
        max_keywords: Ignored; kept for backward compatibility (always returns 1 phrase)
    
    Returns:
        A single key phrase (exactly 3 words) suitable for searching related articles.
    """
    # Load environment variables
    load_dotenv()
    
    # Get API key from environment (OpenAI only)
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found in environment variables")
    
    try:
        # Initialize LangChain components
        llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.3,
            openai_api_key=api_key
        )

        # Create an output parser for a single string
        output_parser = StrOutputParser()

        # Create a prompt template for a SINGLE headline, optimized for a 3-word search query
        template = (
            "You generate search-ready key phrases for finding related news coverage.\n"
            "\n"
            "Headline: {title}\n\n"
            "Task: Return exactly ONE key phrase that consists of exactly THREE words.\n"
            "The phrase must be effective as a search query for related articles.\n"
            "Constraints:\n"
            "- Exactly 3 words (no more, no fewer).\n"
            "- Prefer specific named entities (people, organizations, places), event names, or precise topic terms.\n"
            "- Avoid generic words (e.g., news, update, latest), dates, and filler words.\n"
            "- No punctuation except hyphens inside words; no quotes or emojis.\n"
            "- Use single spaces between words.\n"
            "\n"
            "Output only the three-word phrase, nothing else."
        )

        prompt = ChatPromptTemplate.from_template(template)

        # Compose chain using LCEL (prompt -> llm -> parser)
        chain = prompt | llm | output_parser

        # Invoke the chain with the single title
        raw_phrase = chain.invoke({
            "title": title,
        })

        # Normalize whitespace and enforce exactly three words
        normalized = " ".join(raw_phrase.strip().split())
        # Keep only word/hyphen tokens, drop stray punctuation
        tokens = re.findall(r"[A-Za-z0-9-]+", normalized)
        if not tokens:
            return ""
        phrase_tokens = tokens[:3]
        # If model returned fewer than 3 tokens, return what we have
        phrase = " ".join(phrase_tokens)
        return phrase
        
    except Exception:
        return ""
