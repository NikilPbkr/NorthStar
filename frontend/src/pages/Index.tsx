import Header from "@/components/Header";
import Navigation from "@/components/Navigation";
import StoryList from "@/components/StoryList";
import Chatbot from "@/components/Chatbot";

const Index = () => {
  return (
    <div className="min-h-screen bg-background">
      <div className="container mx-auto max-w-7xl">
        <Header />
        
        <div className="border-t border-border mb-6" />
        
        <Navigation />
        
        <div className="border-t border-border mb-8" />
        
        <div className="grid grid-cols-1 lg:grid-cols-[65fr_35fr] gap-6 px-4 pb-12">
          <StoryList />
          <Chatbot />
        </div>
      </div>
    </div>
  );
};

export default Index;
