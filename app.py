from flask import Flask, jsonify, request
from flask_cors import CORS
import os
from dotenv import load_dotenv
from news_scraper import scrape_top_stories
from bias_analyzer import analyze_bias, summarize_consistent_facts, scrape_articles
from article_summary import filter_relevant_urls_by_summary
from keyword_generator import generate_keywords_from_title
from get_urls import get_urls
from selected_headline import selected_headline
import json
from datetime import datetime

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Sample articles data for testing
SAMPLE_ARTICLES = [
    {
        "id": 1,
        "title": "Breaking: Major Tech Company Announces Revolutionary AI Breakthrough",
        "source": "TechNews",
        "author": "Sarah Johnson",
        "date": "2024-01-15",
        "url": "https://example.com/tech-breakthrough",
        "text": "A major technology company has announced a groundbreaking advancement in artificial intelligence that could revolutionize how we interact with computers...",
        "summary": "Revolutionary AI breakthrough promises to transform computer interactions with unprecedented capabilities.",
        "image": "https://images.unsplash.com/photo-1677442136019-21780ecad995?w=400"
    },
    {
        "id": 2,
        "title": "Climate Summit Reaches Historic Agreement on Carbon Reduction",
        "source": "Global News",
        "author": "Michael Chen",
        "date": "2024-01-14",
        "url": "https://example.com/climate-summit",
        "text": "World leaders have reached a historic agreement at the latest climate summit, committing to unprecedented carbon reduction targets...",
        "summary": "Historic climate agreement sets ambitious carbon reduction targets for participating nations.",
        "image": "https://images.unsplash.com/photo-1611273426858-450d8e3c9fce?w=400"
    },
    {
        "id": 3,
        "title": "Space Exploration Mission Discovers Signs of Ancient Life",
        "source": "Space Daily",
        "author": "Dr. Emily Rodriguez",
        "date": "2024-01-13",
        "url": "https://example.com/space-discovery",
        "text": "A recent space exploration mission has uncovered compelling evidence of ancient microbial life on a distant planet...",
        "summary": "Space mission discovers potential evidence of ancient microbial life on distant planet.",
        "image": "https://images.unsplash.com/photo-1446776877081-d282a0f896e2?w=400"
    },
    {
        "id": 4,
        "title": "Economic Recovery Shows Strong Growth in Q4",
        "source": "Financial Times",
        "author": "Robert Williams",
        "date": "2024-01-12",
        "url": "https://example.com/economic-recovery",
        "text": "The latest economic indicators show robust growth in the fourth quarter, signaling a strong recovery from previous downturns...",
        "summary": "Q4 economic indicators demonstrate robust growth and strong recovery momentum.",
        "image": "https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?w=400"
    },
    {
        "id": 5,
        "title": "Medical Breakthrough: New Treatment Shows Promise for Rare Disease",
        "source": "Health Weekly",
        "author": "Dr. Lisa Park",
        "date": "2024-01-11",
        "url": "https://example.com/medical-breakthrough",
        "text": "Researchers have announced promising results from a new treatment approach for a previously untreatable rare disease...",
        "summary": "New medical treatment shows promising results for previously untreatable rare disease.",
        "image": "https://images.unsplash.com/photo-1559757148-5c350d0d3c56?w=400"
    }
]

@app.route('/api/articles', methods=['GET'])
def get_articles():
    """Get all articles"""
    try:
        # For now, return sample data
        # In production, you would fetch from a database or news API
        return jsonify({
            "articles": SAMPLE_ARTICLES,
            "total": len(SAMPLE_ARTICLES),
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/articles/<int:article_id>', methods=['GET'])
def get_article(article_id):
    """Get a specific article by ID"""
    try:
        article = next((a for a in SAMPLE_ARTICLES if a["id"] == article_id), None)
        if article:
            return jsonify(article)
        else:
            return jsonify({"error": "Article not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/news/scrape', methods=['POST'])
def scrape_news():
    """Scrape news from Bing News"""
    try:
        data = request.get_json()
        category = data.get('category', None)
        
        # Use the news scraper
        headlines = scrape_top_stories(category=category)
        
        # Convert headlines to article format
        articles = []
        for i, headline in enumerate(headlines[:10]):  # Limit to 10 articles
            articles.append({
                "id": len(SAMPLE_ARTICLES) + i + 1,
                "title": headline,
                "source": "Bing News",
                "author": "Various",
                "date": datetime.now().strftime("%Y-%m-%d"),
                "url": f"https://bing.com/news/{i}",
                "text": f"Full article content for: {headline}",
                "summary": headline[:100] + "...",
                "image": f"https://images.unsplash.com/photo-{1500000000000 + i}?w=400"
            })
        
        return jsonify({
            "articles": articles,
            "total": len(articles),
            "category": category or "top stories",
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/news/category/<category>', methods=['GET'])
def get_category_news(category):
    """Get news headlines for a specific category"""
    try:
        # Map frontend categories to backend categories
        category_mapping = {
            'u.s.': 'us',
            'tech': 'technology', 
            'health': 'science',  # Map health to science since health isn't available
            'business': 'world'   # Map business to world since business isn't available
        }
        
        # Convert to lowercase and apply mapping
        mapped_category = category_mapping.get(category.lower(), category.lower())
        
        # Use the news scraper
        headlines = scrape_top_stories(category=mapped_category)
        
        # Convert headlines to article format
        articles = []
        for i, headline in enumerate(headlines[:10]):  # Limit to 10 articles
            articles.append({
                "id": i + 1,
                "title": headline,
                "source": "Bing News",
                "author": "Various",
                "date": datetime.now().strftime("%Y-%m-%d"),
                "url": f"https://bing.com/news/{i}",
                "text": f"Full article content for: {headline}",
                "summary": headline[:100] + "...",
                "image": f"https://images.unsplash.com/photo-{1500000000000 + i}?w=400"
            })
        
        return jsonify({
            "articles": articles,
            "total": len(articles),
            "category": category,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/headline/analyze', methods=['POST'])
def analyze_headline():
    """Analyze a headline using the full backend logic chain"""
    try:
        data = request.get_json()
        headline = data.get('headline', '')
        
        if not headline:
            return jsonify({"error": "Headline is required"}), 400
        
        # Run the full backend logic chain
        # 1. Generate keywords from headline
        keywords = generate_keywords_from_title(headline)
        
        # 2. Get URLs for keywords
        urls = get_urls(keywords)
        
        # 3. Filter relevant URLs
        relevant_urls = filter_relevant_urls_by_summary(headline, urls, limit=4)
        
        # 4. Scrape article content
        articles_content = scrape_articles(relevant_urls)
        
        if not articles_content:
            return jsonify({
                "headline": headline,
                "keywords": keywords,
                "urls": relevant_urls,
                "analysis": {"error": "Could not scrape any articles"},
                "timestamp": datetime.now().isoformat()
            })
        
        # 5. Analyze bias
        bias_report = analyze_bias(articles_content)
        
        # 6. Generate unbiased summary
        unbiased_summary = summarize_consistent_facts(articles_content, bias_report)
        
        # 7. Format the analysis result
        analysis_result = {
            "unbiased_summary": unbiased_summary,
            "bias_breakdown": bias_report,
            "individual_reports": [
                {
                    "url": url,
                    "bias_score": report.get('bias_score', 0.0),
                    "bias_label": "Left" if report.get('bias_score', 0) < -0.3 else "Right" if report.get('bias_score', 0) > 0.3 else "Center",
                    "justification": report.get('reasoning', 'No analysis available')
                }
                for url, report in zip(relevant_urls, bias_report.values())
            ]
        }
        
        return jsonify({
            "headline": headline,
            "keywords": keywords,
            "urls": relevant_urls,
            "analysis": analysis_result,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/analyze', methods=['POST'])
def analyze_bias_endpoint():
    """Analyze bias in articles"""
    try:
        data = request.get_json()
        headline = data.get('headline', '')
        
        if not headline:
            return jsonify({"error": "Headline is required"}), 400
        
        # For demo purposes, return mock analysis
        # In production, you would use the actual bias analyzer
        mock_analysis = {
            "keyphrase": headline.split()[0] if headline else "analysis",
            "urls": [
                "https://example.com/source1",
                "https://example.com/source2",
                "https://example.com/source3",
                "https://example.com/source4"
            ],
            "unbiased_summary": f"Based on analysis of multiple sources regarding '{headline}', the key facts indicate a balanced perspective on this topic. The information has been cross-referenced to provide an objective summary.",
            "individual_reports": [
                {
                    "url": "https://example.com/source1",
                    "bias_label": "Center",
                    "score": 0.1,
                    "justification": "This source presents facts objectively with minimal editorial bias."
                },
                {
                    "url": "https://example.com/source2",
                    "bias_label": "Left-Leaning",
                    "score": -0.3,
                    "justification": "Slight left-leaning perspective evident in framing and word choice."
                },
                {
                    "url": "https://example.com/source3",
                    "bias_label": "Right-Leaning",
                    "score": 0.4,
                    "justification": "Conservative framing and emphasis on certain aspects over others."
                },
                {
                    "url": "https://example.com/source4",
                    "bias_label": "Center",
                    "score": -0.1,
                    "justification": "Generally balanced reporting with minor editorial tendencies."
                }
            ]
        }
        
        return jsonify(mock_analysis)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chatbot interactions"""
    try:
        data = request.get_json()
        message = data.get('message', '')
        
        if not message:
            return jsonify({"error": "Message is required"}), 400
        
        # Mock response for demo
        responses = [
            "That's an interesting question about current events. Let me help you find relevant information.",
            "I can help you analyze news articles and provide unbiased summaries. What would you like to know?",
            "Based on the latest news, I can provide insights on various topics. What interests you?",
            "I'm here to help you navigate through news and provide balanced perspectives. How can I assist?"
        ]
        
        import random
        response = random.choice(responses)
        
        return jsonify({
            "response": response,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    })

if __name__ == '__main__':
    print("Starting North Star Backend Server...")
    print("Server will be available at: http://localhost:5050")
    print("API endpoints:")
    print("  GET  /api/articles - Get all articles")
    print("  GET  /api/articles/<id> - Get specific article")
    print("  POST /api/news/scrape - Scrape news from Bing")
    print("  POST /api/analyze - Analyze article bias")
    print("  POST /api/chat - Chatbot interaction")
    print("  GET  /api/health - Health check")
    
    app.run(host='0.0.0.0', port=5050, debug=True)
