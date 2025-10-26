import { motion, AnimatePresence } from "framer-motion";
import { useEffect, useState } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import ArticleModal from "./ArticleModal";
import { useNavigate } from "react-router-dom";

type Story = { id: number; title: string; source?: string; author?: string; date?: string };

const StoryList = () => {
  const [currentPage, setCurrentPage] = useState(0);
  const navigate = useNavigate();
  const [stories, setStories] = useState<Story[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedArticle, setSelectedArticle] = useState<Story | null>(null);
  const storiesPerPage = 3;
  const totalPages = Math.max(1, Math.ceil(stories.length / storiesPerPage));

  useEffect(() => {
    let cancelled = false;
    async function fetchStories() {
      try {
        setLoading(true);
        setError(null);
  const res = await fetch("/api/stories?limit=15");
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        const titles: string[] = Array.isArray(data) ? data : data.stories;
        const mapped: Story[] = (titles || []).map((t, i) => ({ id: i + 1, title: String(t || "") }));
        if (!cancelled) setStories(mapped);
      } catch (e: any) {
        if (!cancelled) setError(e?.message || "Failed to load stories");
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    fetchStories();
    return () => { cancelled = true; };
  }, []);

  const currentStories = stories.slice(
    currentPage * storiesPerPage,
    (currentPage + 1) * storiesPerPage
  );

  const nextPage = () => {
    if (currentPage < totalPages - 1) {
      setCurrentPage((prev) => prev + 1);
    }
  };

  const prevPage = () => {
    if (currentPage > 0) {
      setCurrentPage((prev) => prev - 1);
    }
  };

  return (
    <>
      <div className="bg-panel rounded-3xl p-8 h-[600px] flex flex-col shadow-xl">
      <h2 className="font-display text-4xl font-bold text-center mb-8">
        TODAY'S TOP STORIES
      </h2>
      
      <div className="flex-1 flex flex-col justify-center space-y-8">
        {loading && (
          <div className="text-center text-muted-foreground">Loading top stories…</div>
        )}
        {error && !loading && (
          <div className="text-center text-red-400">{error}</div>
        )}
        <AnimatePresence mode="wait">
          <motion.div
            key={currentPage}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.3 }}
            className="space-y-8"
          >
            {!loading && !error && currentStories.map((story, index) => (
              <motion.div
                key={story.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className="group cursor-pointer"
                onClick={() => navigate(`/analysis?headline=${encodeURIComponent(story.title)}`)}
              >
                <div className="flex items-start gap-4">
                  <span className="font-display text-5xl font-bold text-muted-foreground group-hover:text-accent transition-colors duration-300">
                    {currentPage * storiesPerPage + index + 1}
                  </span>
                  <h3 className="font-sans text-xl leading-relaxed text-panel-foreground group-hover:text-accent transition-colors duration-300 pt-2">
                    {story.title}
                  </h3>
                </div>
              </motion.div>
            ))}
          </motion.div>
        </AnimatePresence>
      </div>

      <div className="flex items-center justify-center gap-4 mt-8">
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
      
      {/* Analysis opens in a new route; modal kept for potential reuse */}
    </>
  );
};

export default StoryList;
