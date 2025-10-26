import { useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";

const categories = [
  "SCIENCE",
  "SPORTS", 
  "U.S.",
  "TECH",
  "ENTERTAINMENT",
  "HEALTH",
  "BUSINESS",
  "POLITICS",
];

const Navigation = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [isHovered, setIsHovered] = useState(false);

  const handleCategoryClick = (category: string) => {
    navigate(`/category/${category.toLowerCase()}`);
  };

  const isActiveCategory = (category: string) => {
    return location.pathname === `/category/${category.toLowerCase()}`;
  };

  return (
    <nav 
      className="relative mb-8 px-4"
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      <div 
        className={`flex gap-4 overflow-x-auto pb-2 scrollbar-thin transition-all duration-300 ${
          isHovered ? 'scrollbar-visible' : ''
        }`}
        style={{ scrollbarColor: isHovered ? 'hsl(var(--muted-foreground)) transparent' : 'transparent transparent' }}
      >
        {categories.map((category) => (
          <button
            key={category}
            onClick={() => handleCategoryClick(category)}
            className={`
              px-8 py-3 rounded-full text-sm font-medium tracking-wider whitespace-nowrap
              transition-all duration-300
              ${
                isActiveCategory(category)
                  ? "bg-secondary text-secondary-foreground"
                  : "bg-muted/50 text-muted-foreground hover:bg-secondary/70 hover:text-secondary-foreground"
              }
            `}
          >
            {category}
          </button>
        ))}
      </div>
    </nav>
  );
};

export default Navigation;