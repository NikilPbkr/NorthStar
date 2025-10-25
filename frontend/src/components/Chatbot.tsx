import { motion, AnimatePresence } from "framer-motion";
import { useState } from "react";
import { Send, Compass } from "lucide-react";

const Chatbot = () => {
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState<Array<{ role: string; content: string }>>([]);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim() || isLoading) return;

    setMessages([...messages, { role: "user", content: message }]);
    setMessage("");
    setIsLoading(true);

    // Simulate bot response
    setTimeout(() => {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "I'm here to help you navigate the news. What would you like to know?",
        },
      ]);
      setIsLoading(false);
    }, 2000);
  };

  return (
    <div className="bg-panel rounded-3xl p-8 h-[600px] flex flex-col shadow-xl">
      <h2 className="font-display text-4xl font-bold text-center mb-6">Stargazer</h2>
      
      <div className="flex-1 overflow-y-auto mb-6 space-y-4 scrollbar-thin">
        {messages.length === 0 && !isLoading ? (
          <div className="h-full flex items-center justify-center">
            <p className="text-muted-foreground text-center text-lg">
              Navigate the news...
            </p>
          </div>
        ) : (
          <>
            {messages.map((msg, idx) => (
              <motion.div
                key={idx}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className={`p-4 rounded-2xl ${
                  msg.role === "user"
                    ? "bg-secondary ml-8"
                    : "bg-muted/50 mr-8"
                }`}
              >
                <p className="text-sm leading-relaxed">{msg.content}</p>
              </motion.div>
            ))}
            {isLoading && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex items-center justify-center gap-2 p-4"
              >
                <motion.div
                  animate={{ opacity: [0.3, 1, 0.3] }}
                  transition={{ duration: 1.5, repeat: Infinity, ease: "easeInOut" }}
                  className="text-accent"
                >
                  <Compass className="w-6 h-6" />
                </motion.div>
              </motion.div>
            )}
          </>
        )}
      </div>

      <form onSubmit={handleSubmit} className="relative">
        <input
          type="text"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder="Navigate the news... Ask about a topic or event."
          disabled={isLoading}
          className="w-full px-6 py-4 pr-24 rounded-2xl bg-input border border-border focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20 focus:shadow-[0_0_20px_hsl(var(--accent)/0.3)] text-foreground placeholder:text-muted-foreground transition-all duration-300 disabled:opacity-50"
        />
        <AnimatePresence>
          {!message && !isLoading && (
            <motion.div
              initial={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.2 }}
              className="absolute right-14 top-1/2 -translate-y-1/2 text-muted-foreground/50 pointer-events-none"
            >
              <Compass className="w-5 h-5" />
            </motion.div>
          )}
        </AnimatePresence>
        <motion.button
          type="submit"
          disabled={isLoading}
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.9 }}
          className="absolute right-2 top-1/2 -translate-y-1/2 p-2 rounded-xl bg-accent hover:bg-accent/80 transition-colors duration-300 disabled:opacity-50"
        >
          <Send className="w-5 h-5 text-accent-foreground" />
        </motion.button>
      </form>
    </div>
  );
};

export default Chatbot;
