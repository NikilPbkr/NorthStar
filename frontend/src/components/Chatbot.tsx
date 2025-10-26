import { useState } from "react";
import { Send, Search } from "lucide-react";
import { useNavigate } from "react-router-dom";

const Chatbot = () => {
  const [message, setMessage] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim() || isLoading) return;

    // Navigate to analysis page with the user's input as headline
    navigate('/analysis', { state: { headline: message.trim() } });
    setMessage("");
  };

  return (
    <div className="bg-panel rounded-3xl p-8 h-[600px] flex flex-col shadow-xl">
      <h2 className="font-display text-4xl font-bold text-center mb-6">
        Headline Analyzer
      </h2>
      
      <div className="flex-1 flex items-center justify-center mb-6">
        <div className="text-center">
          <Search className="w-16 h-16 text-accent mx-auto mb-4" />
          <p className="text-muted-foreground text-lg mb-2">
            Enter any headline or topic
          </p>
          <p className="text-sm text-muted-foreground">
            Get unbiased analysis and bias breakdown
          </p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="relative">
        <input
          type="text"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder="Enter a headline or topic to analyze..."
          disabled={isLoading}
          className="w-full px-6 py-4 pr-24 rounded-2xl bg-input border border-border focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20 text-foreground placeholder:text-muted-foreground transition-all duration-300 disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={isLoading}
          className="absolute right-2 top-1/2 -translate-y-1/2 p-2 rounded-xl bg-accent hover:bg-accent/80 transition-colors duration-300 disabled:opacity-50"
        >
          <Send className="w-5 h-5 text-accent-foreground" />
        </button>
      </form>
    </div>
  );
};

export default Chatbot;