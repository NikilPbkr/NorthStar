import { motion } from "framer-motion";
import { Navigation } from "lucide-react";

const Header = () => {
  return (
    <header className="pt-8 pb-6 px-4">
      <div className="flex flex-col items-center justify-center mb-6">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
          className="mb-2"
        >
          <Navigation className="w-12 h-12 text-primary fill-primary drop-shadow-[0_0_25px_hsl(var(--star-glow))] drop-shadow-[0_0_45px_hsl(var(--star-glow)/0.5)]" />
        </motion.div>
        <h1 className="font-display text-6xl md:text-7xl font-bold tracking-wider text-primary">
          NORTH STAR
        </h1>
      </div>
    </header>
  );
};

export default Header;
