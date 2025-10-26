import { useState, useEffect } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { useNavigate } from "react-router-dom";

interface Article {
  id: number;
  title: string;
  source: string;
  author: string;
  date: string;
  url: string;
  text: string;
  summary: string;
  image: string;
}

const StoryList = () => {
  const [stories, setStories] = useState<Article[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [currentPage, setCurrentPage] = useState(0);
  const navigate = useNavigate();
  const storiesPerPage = 3;

  useEffect(() => {
    fetchStories();
  }, []);

  const fetchStories = async () => {
    try {
      setLoading(true);
      const response = await fetch('/api/news/scrape', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ category: null })
      });
      if (!response.ok) throw new Error('Failed to fetch stories');
      const data = await response.json();
      setStories(data.articles || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const currentStories = stories.slice(
    currentPage * storiesPerPage,
    (currentPage + 1) * storiesPerPage
  );

  const totalPages = Math.ceil(stories.length / storiesPerPage);

  const nextPage = () => {
    if (currentPage < totalPages - 1) {
      setCurrentPage(currentPage + 1);
    }
  };

  const prevPage = () => {
    if (currentPage > 0) {
      setCurrentPage(currentPage - 1);
    }
  };

  const handleHeadlineClick = (headline: string) => {
    // Navigate to analysis page with the headline
    navigate('/analysis', { state: { headline } });
  };

  return (
    <div className="bg-panel rounded-3xl p-8 h-[600px] flex flex-col shadow-xl">
      <h2 className="font-display text-4xl font-bold text-center mb-8">
        TODAY'S TOP STORIES
      </h2>
      
      {loading && (
        <div className="flex-1 flex items-center justify-center">
          <div className="flex items-center gap-3">
            <div className="w-2 h-2 bg-accent rounded-full animate-pulse" />
            <div className="w-2 h-2 bg-accent rounded-full animate-pulse" />
            <div className="w-2 h-2 bg-accent rounded-full animate-pulse" />
          </div>
          <p className="text-muted-foreground ml-4">Loading articles...</p>
        </div>
      )}
      
      {error && (
        <div className="flex-1 flex items-center justify-center">
          <p className="text-red-500">Error: {error}</p>
        </div>
      )}
      
      {!loading && !error && stories.length === 0 && (
        <div className="flex-1 flex items-center justify-center">
          <p className="text-muted-foreground">No articles found</p>
        </div>
      )}
      
      {!loading && !error && stories.length > 0 && (
        <div className="flex-1 flex flex-col justify-center space-y-8">
          <div className="space-y-8">
            {currentStories.map((story, index) => (
              <div
                key={story.id}
                className="group cursor-pointer"
                onClick={() => handleHeadlineClick(story.title)}
              >
                <div className="flex items-start gap-4">
                  <span className="font-display text-5xl font-bold text-muted-foreground group-hover:text-accent transition-colors duration-300">
                    {currentPage * storiesPerPage + index + 1}
                  </span>
                  <h3 className="font-sans text-xl leading-relaxed text-panel-foreground group-hover:text-accent transition-colors duration-300 pt-2">
                    {story.title}
                  </h3>
                </div>
              </div>
            ))}
          </div>
          
          <div className="flex items-center justify-center gap-6 mt-8">
            <button
              onClick={prevPage}
              disabled={currentPage === 0}
              className="p-2 rounded-full bg-secondary hover:bg-secondary/70 disabled:opacity-30 disabled:cursor-not-allowed transition-all duration-300"
            >
              <ChevronLeft className="w-5 h-5" />
            </button>
            
            <div className="flex gap-2">
              {Array.from({ length: totalPages }).map((_, i) => (
                <button
                  key={i}
                  onClick={() => setCurrentPage(i)}
                  className={`w-2 h-2 rounded-full transition-all duration-300 ${
                    i === currentPage ? "bg-accent w-8" : "bg-muted hover:bg-muted-foreground"
                  }`}
                />
              ))}
            </div>
            
            <button
              onClick={nextPage}
              disabled={currentPage === totalPages - 1}
              className="p-2 rounded-full bg-secondary hover:bg-secondary/70 disabled:opacity-30 disabled:cursor-not-allowed transition-all duration-300"
            >
              <ChevronRight className="w-5 h-5" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default StoryList;