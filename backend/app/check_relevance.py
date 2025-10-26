from typing import Optional

from dotenv import load_dotenv
import os
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser


def check_relevance(headline: str, summary: str, threshold: float = 0.7, *, model: str = "gpt-3.5-turbo") -> bool:
	"""
	Return True if the summary is relevant to the headline, else False.

	Uses a lightweight LangChain prompt to get a relevance score in [0.0, 1.0]
	and compares it to the threshold.

	Contract
	- Inputs:
	  - headline: news headline/title string
	  - summary: article summary or extracted content snippet
	  - threshold: float in [0,1]; decision is (score >= threshold)
	  - model: Chat model name for OpenAI via LangChain
	- Output: bool
	- Errors: returns False on unexpected parsing/model errors
	"""
	if not isinstance(headline, str) or not isinstance(summary, str):
		# Always return a boolean; invalid inputs are treated as not relevant
		return False
	headline = headline.strip()
	summary = summary.strip()
	if not headline or not summary:
		return False

	# Load environment and pick up OpenAI API key
	load_dotenv()
	api_key = os.getenv("OPENAI_API_KEY")

	# Prompt: ask the model for a single numeric score in [0,1]
	prompt = ChatPromptTemplate.from_template(
		"""
		You are a careful evaluator of topical relevance.
		Given a Headline and a Summary, rate how relevant the Summary is to the Headline on a scale from 0.0 (not related) to 1.0 (highly related).

		Respond with ONLY a single decimal number between 0 and 1 (e.g., 0.82). Do not add any words.

		Headline: {headline}
		Summary: {summary}
		"""
	)

	llm = ChatOpenAI(model=model, temperature=0, openai_api_key=api_key)
	chain = prompt | llm | StrOutputParser()

	try:
		raw = chain.invoke({"headline": headline, "summary": summary}).strip()
		# Parse a float like "0.82"; clamp to [0,1] just in case
		score = float(raw)
		if score < 0:
			score = 0.0
		elif score > 1:
			score = 1.0
		return score >= threshold
	except Exception:
		# On any unexpected error, default to not relevant
		return False
