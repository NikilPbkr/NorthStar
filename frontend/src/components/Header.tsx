import { Navigation } from "lucide-react";
import { useNavigate, useLocation } from "react-router-dom";

const Header = () => {
  const navigate = useNavigate();
  const location = useLocation();
  
  const handleLogoClick = () => {
    navigate('/');
  };

  return (
    <header className="pt-8 pb-6 px-4">
      <div className="flex flex-col items-center justify-center mb-6">
        <div className="mb-2">
          <Navigation className="w-12 h-12 text-primary fill-primary" />
        </div>
        <h1 
          className={`font-display text-6xl md:text-7xl font-bold tracking-wider text-primary ${
            location.pathname !== '/' ? 'cursor-pointer hover:text-accent transition-colors duration-300' : ''
          }`}
          onClick={location.pathname !== '/' ? handleLogoClick : undefined}
        >
          NORTH STAR
        </h1>
      </div>
    </header>
  );
};

export default Header;
