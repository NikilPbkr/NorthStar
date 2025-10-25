import { motion, AnimatePresence } from "framer-motion";
import { useState } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import ArticleModal from "./ArticleModal";

const stories = [
  { id: 1, title: "Global Climate Summit Reaches Historic Agreement", source: "World News", author: "Jane Smith", date: "Jan 15, 2025" },
  { id: 2, title: "Breakthrough in Quantum Computing Announced", source: "Tech Today", author: "John Doe", date: "Jan 14, 2025" },
  { id: 3, title: "International Markets Rally on Economic Data", source: "Finance Daily", author: "Sarah Johnson", date: "Jan 14, 2025" },
  { id: 4, title: "Space Agency Unveils Plans for Mars Mission", source: "Space News", author: "Mike Chen", date: "Jan 13, 2025" },
  { id: 5, title: "New Study Reveals Benefits of Mediterranean Diet", source: "Health Watch", author: "Dr. Lisa Brown", date: "Jan 13, 2025" },
  { id: 6, title: "Tech Giants Announce AI Safety Initiative", source: "Tech Today", author: "Alex Turner", date: "Jan 12, 2025" },
  { id: 7, title: "Global Education Reform Gains Momentum", source: "Education Times", author: "Maria Garcia", date: "Jan 12, 2025" },
  { id: 8, title: "Renewable Energy Surpasses Fossil Fuels", source: "Green Planet", author: "Tom Wilson", date: "Jan 11, 2025" },
  { id: 9, title: "Medical Researchers Make Cancer Treatment Advance", source: "Health Watch", author: "Dr. Emily White", date: "Jan 11, 2025" },
];

const StoryList = () => {
  const [currentPage, setCurrentPage] = useState(0);
  const [selectedArticle, setSelectedArticle] = useState<typeof stories[0] | null>(null);
  const storiesPerPage = 3;
  const totalPages = Math.ceil(stories.length / storiesPerPage);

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
        <AnimatePresence mode="wait">
          <motion.div
            key={currentPage}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.3 }}
            className="space-y-8"
          >
            {currentStories.map((story, index) => (
              <motion.div
                key={story.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className="group cursor-pointer"
                onClick={() => setSelectedArticle(story)}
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
      
      <ArticleModal 
        article={selectedArticle} 
        onClose={() => setSelectedArticle(null)} 
      />
    </>
  );
};

export default StoryList;
