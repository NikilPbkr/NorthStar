import { motion, AnimatePresence } from "framer-motion";
import { X } from "lucide-react";

interface Article {
  id: number;
  title: string;
  source?: string;
  author?: string;
  date?: string;
  image?: string;
  content?: string;
}

interface ArticleModalProps {
  article: Article | null;
  onClose: () => void;
}

const ArticleModal = ({ article, onClose }: ArticleModalProps) => {
  if (!article) return null;

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-background/80 backdrop-blur-sm"
        onClick={onClose}
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.95 }}
          transition={{ duration: 0.2 }}
          className="relative w-full max-w-4xl max-h-[90vh] bg-panel rounded-3xl shadow-2xl overflow-hidden"
          onClick={(e) => e.stopPropagation()}
        >
          <button
            onClick={onClose}
            className="absolute top-6 right-6 z-10 p-2 rounded-full bg-secondary/80 hover:bg-secondary transition-colors"
          >
            <X className="w-5 h-5" />
          </button>

          <div className="overflow-y-auto max-h-[90vh] scrollbar-thin">
            <div className="p-8 md:p-12">
              <h1 className="font-display text-4xl md:text-5xl font-bold mb-4 pr-12">
                {article.title}
              </h1>
              
              <div className="flex flex-wrap gap-2 text-sm text-muted-foreground mb-8">
                {article.source && <span>{article.source}</span>}
                {article.author && <span>• {article.author}</span>}
                {article.date && <span>• {article.date}</span>}
              </div>

              {article.image && (
                <img
                  src={article.image}
                  alt={article.title}
                  className="w-full h-64 md:h-96 object-cover rounded-2xl mb-8"
                />
              )}

              <div className="prose prose-invert max-w-none">
                <p className="text-lg leading-relaxed text-foreground/90">
                  {article.content || "Article content would appear here. In a real application, this would display the full article text with proper formatting, images, and multimedia content."}
                </p>
              </div>
            </div>
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
};

export default ArticleModal;
