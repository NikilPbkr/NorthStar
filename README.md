# NorthStar
**Guiding you to balanced news**

A news bias analysis tool built for **Hack OHI/O**.

Built for **Hack OHI/O 2025** by [Nikil Prabhakar](https://github.com/NikilPbkr), [nihatalele](https://github.com/nihatalele), [aanyat22](https://github.com/aanyat22), and [shirishp16](https://github.com/shirishp16). This is a standalone copy of the team project; the original remains at https://github.com/nihatalele/NorthStar.

---

## 1. The Problem
In today's media landscape, it's increasingly difficult to distinguish fact from opinion. News polarization and hidden biases can skew public perception, making it challenging for readers to find objective and balanced information. With the overwhelming amount of news sources available, readers need a way to understand how different outlets frame the same story and identify the consistent facts.

## 2. Our Solution
**NorthStar** is a web-based tool that analyzes news articles across multiple sources to uncover underlying bias and deliver objective summaries. Simply enter a news headline, and NorthStar will:

- 🔍 **Find Related Articles:** Automatically searches and scrapes multiple news sources covering the same story
- 🧭 **Analyze Political Bias:** Assigns each article a bias score from -1.0 (Strongly Left) to 1.0 (Strongly Right)
- 💬 **Identify Loaded Language:** Detects emotionally charged words and framing techniques  
- ⚖️ **Generate Unbiased Summaries:** Cross-references all sources to extract only the consistent, verified facts
- 📊 **Provide Transparency:** Shows individual bias reports with justifications for each score

Our goal is to empower readers to cut through media spin and understand the core facts of any news story.

---

## 3. Tech Stack
NorthStar was built using a modern tech stack focused on rapid development and powerful AI-driven analysis:

**Frontend:**  
- React + TypeScript  
- Vite (build tool)  
- Tailwind CSS + shadcn-ui components  
- React Router for navigation  
- TanStack Query for data fetching  

**Backend:**  
- Python 3  
- Flask (REST API)  
- Flask-CORS (cross-origin requests)  

**AI/ML:**  
- OpenAI GPT-4o & GPT-3.5-turbo  
- LangChain (prompt engineering & output parsing)  
- Pydantic (structured output validation)  

**Web Scraping:**  
- Beautiful Soup 4  
- Requests library  
- Bing News for headline discovery  

**Core Features:**
- **Keyword Generation:** LLM extracts 3-word search phrases from headlines
- **URL Discovery:** Searches for related articles across news sources
- **Relevance Filtering:** AI-powered filtering to find articles about the same event
- **Bias Analysis:** Individual article analysis with structured output
- **Cross-Referencing:** Synthesizes multiple sources into unbiased summaries

---

## 4. How to Run It Locally

### Prerequisites  
- Python 3.8 or higher  
- Node.js 16+ and npm  
- OpenAI API key  

### Installation

**1. Clone the repository:**
```bash
git clone https://github.com/NikilPbkr/NorthStar.git
cd NorthStar
```

**2. Set up the Backend:**
```bash
# Install Python dependencies
pip install flask flask-cors requests beautifulsoup4 python-dotenv langchain langchain-openai pydantic

# Create a .env file in the root directory
echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
```

**3. Set up the Frontend:**
```bash
cd frontend
npm install
cd ..
```

### Running the App

**Start the Backend Server:**
```bash
# From the root directory
python app.py
```
The backend will start on `http://localhost:5050`

**Start the Frontend App:**
```bash
# In a new terminal, from the root directory
cd frontend
npm run dev
```
The frontend will start on `http://localhost:5173`

Your app should now be running! Open your browser to `http://localhost:5173`

---

## 5. API Endpoints

The backend provides the following REST API endpoints:

- `GET /api/health` - Health check endpoint
- `GET /api/articles` - Get sample articles  
- `GET /api/articles/<id>` - Get specific article by ID
- `POST /api/news/scrape` - Scrape news from Bing News by category
- `GET /api/news/category/<category>` - Get headlines for a specific category
- `POST /api/headline/analyze` - Analyze a headline (full pipeline)
  - Input: `{"headline": "your headline here"}`
  - Returns: keywords, relevant URLs, bias analysis, and unbiased summary
- `POST /api/analyze` - Analyze bias in articles (mock data)
- `POST /api/chat` - Chatbot interaction (mock data)

---

## 6. Project Structure

```
NorthStar/
├── app.py                      # Main Flask application
├── backend/
│   └── app/
│       ├── server.py           # Alternative Flask server
│       ├── bias_analyzer.py    # Core bias analysis logic
│       ├── keyword_generator.py# LLM-based keyword extraction
│       ├── get_urls.py         # URL discovery
│       ├── article_summary.py  # Relevance filtering
│       ├── check_relevance.py  # Article relevance checker
│       ├── news_scraper.py     # News headline scraper
│       └── selected_headline.py# Full pipeline orchestration
├── frontend/
│   ├── src/
│   │   ├── components/         # React components
│   │   ├── pages/              # Page components
│   │   ├── hooks/              # Custom React hooks
│   │   └── lib/                # Utility functions
│   ├── package.json            # Frontend dependencies
│   └── vite.config.ts          # Vite configuration
├── .env                        # Environment variables (create this)
└── README.md                   # This file
```

---

## 7. How It Works

1. **User Input:** User enters a news headline they want to analyze
2. **Keyword Generation:** GPT-3.5-turbo extracts a 3-word search phrase
3. **URL Discovery:** System searches for related articles using the keywords
4. **Relevance Filtering:** LLM filters URLs to find articles about the same event
5. **Article Scraping:** Content is extracted from the top 4 relevant URLs
6. **Bias Analysis:** Each article is analyzed individually:
   - Loaded language detection
   - Framing analysis
   - Source attribution review
   - Omission identification
7. **Scoring:** Each article receives a bias score (-1.0 to 1.0) and label
8. **Cross-Referencing:** GPT-4o synthesizes all articles to extract consistent facts
9. **Output:** User receives:
   - Unbiased summary of the event
   - Individual bias reports for each source
   - Justifications for each bias score

---

## 8. Challenges We Ran Into
- **Web Scraping Reliability:** Many news sites have anti-scraping measures, requiring robust error handling
- **LLM Consistency:** Ensuring structured output from language models required careful prompt engineering and Pydantic validation
- **Relevance Filtering:** Distinguishing between articles about the same event vs. similar topics was challenging
- **Performance:** Analyzing multiple articles sequentially takes time; had to balance thoroughness with speed
- **API Rate Limits:** Managing OpenAI API calls efficiently to stay within rate limits

---

## 9. What's Next For NorthStar
- **Real-time Updates:** Monitor breaking news and provide live bias analysis
- **Chrome Extension:** Analyze bias directly while browsing news sites
- **Sentiment Analysis:** Add emotional tone detection to complement bias analysis
- **Historical Tracking:** Track how bias in coverage of a story changes over time
- **Source Credibility:** Integrate fact-checking and source reliability ratings
- **User Accounts:** Save analyzed articles and build personalized feeds
- **Visualization:** Better charts and graphs to visualize bias across sources
- **Support More Languages:** Expand beyond English news sources

---

## 10. Environment Variables

Create a `.env` file in the root directory with:

```
OPENAI_API_KEY=your_openai_api_key_here
```

---

## 11. License

This project was created for educational purposes as part of Hack OHI/O hackathon.



