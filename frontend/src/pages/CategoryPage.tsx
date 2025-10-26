import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import Header from "@/components/Header";
import Navigation from "@/components/Navigation";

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

const CategoryPage = () => {
  const { category } = useParams<{ category: string }>();
  const navigate = useNavigate();
  const [stories, setStories] = useState<Article[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (category) {
      fetchCategoryStories(category);
    }
  }, [category]);

  const fetchCategoryStories = async (cat: string) => {
    try {
      setLoading(true);
      const response = await fetch(`/api/news/category/${cat}`);
      if (!response.ok) throw new Error('Failed to fetch stories');
      const data = await response.json();
      setStories(data.articles || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const handleHeadlineClick = (headline: string) => {
    navigate('/analysis', { state: { headline } });
  };

  return (
    <div className="min-h-screen bg-background">
      <div className="container mx-auto max-w-7xl">
        <Header />
        
        <div className="border-t border-border mb-6" />
        
        <Navigation />
        
        <div className="border-t border-border mb-8" />
        
        <div className="px-4 pb-12">
          <div className="max-w-4xl mx-auto">
            <h2 className="text-3xl font-bold text-center mb-8 capitalize">
              {category} News
            </h2>
            
            {loading && (
              <div className="flex items-center justify-center py-20">
                <div className="flex items-center gap-3">
                  <div className="w-2 h-2 bg-accent rounded-full animate-pulse" />
                  <div className="w-2 h-2 bg-accent rounded-full animate-pulse" />
                  <div className="w-2 h-2 bg-accent rounded-full animate-pulse" />
                </div>
                <p className="text-muted-foreground ml-4">Loading articles...</p>
              </div>
            )}
            
            {error && (
              <div className="flex items-center justify-center py-20">
                <p className="text-red-500">Error: {error}</p>
              </div>
            )}
            
            {!loading && !error && stories.length === 0 && (
              <div className="flex items-center justify-center py-20">
                <p className="text-muted-foreground">No articles found</p>
              </div>
            )}
            
            {!loading && !error && stories.length > 0 && (
              <div className="space-y-8">
                {stories.map((story, index) => (
                  <div
                    key={story.id}
                    className="group cursor-pointer bg-panel rounded-2xl p-6 shadow-lg hover:shadow-xl transition-shadow duration-300"
                    onClick={() => handleHeadlineClick(story.title)}
                  >
                    <div className="flex items-start gap-4">
                      <span className="font-display text-4xl font-bold text-muted-foreground group-hover:text-accent transition-colors duration-300">
                        {index + 1}
                      </span>
                      <div className="flex-1">
                        <h3 className="font-sans text-xl leading-relaxed text-panel-foreground group-hover:text-accent transition-colors duration-300 mb-2">
                          {story.title}
                        </h3>
                        <p className="text-sm text-muted-foreground">
                          {story.source} • {story.date}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default CategoryPage;

