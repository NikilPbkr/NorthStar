import React from 'react';
import { motion } from 'framer-motion';

interface Star {
  id: number;
  x: number;
  y: number;
  size: number;
  opacity: number;
  twinkleDelay: number;
}

interface Constellation {
  id: number;
  name: string;
  stars: number[];
  connections: [number, number][];
}

const ConstellationBackground: React.FC = () => {
  // Generate random stars
  const generateStars = (count: number): Star[] => {
    return Array.from({ length: count }, (_, i) => ({
      id: i,
      x: Math.random() * 100,
      y: Math.random() * 100,
      size: Math.random() * 3 + 1,
      opacity: Math.random() * 0.8 + 0.2,
      twinkleDelay: Math.random() * 2,
    }));
  };

  // Define constellation patterns
  const constellations: Constellation[] = [
    {
      id: 1,
      name: 'Orion',
      stars: [0, 1, 2, 3, 4, 5],
      connections: [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 0]]
    },
    {
      id: 2,
      name: 'Ursa Major',
      stars: [6, 7, 8, 9, 10, 11, 12],
      connections: [[6, 7], [7, 8], [8, 9], [9, 10], [10, 11], [11, 12], [12, 6]]
    },
    {
      id: 3,
      name: 'Cassiopeia',
      stars: [13, 14, 15, 16, 17],
      connections: [[13, 14], [14, 15], [15, 16], [16, 17], [17, 13]]
    }
  ];

  const stars = generateStars(50);

  return (
    <div className="fixed inset-0 -z-10 overflow-hidden">
      {/* Background gradient */}
      <div className="absolute inset-0 bg-gradient-to-br from-slate-900 via-blue-900 to-indigo-900" />
      
      {/* Stars */}
      {stars.map((star) => (
        <motion.div
          key={star.id}
          className="absolute rounded-full bg-white"
          style={{
            left: `${star.x}%`,
            top: `${star.y}%`,
            width: `${star.size}px`,
            height: `${star.size}px`,
            opacity: star.opacity,
          }}
          animate={{
            opacity: [star.opacity, star.opacity * 0.3, star.opacity],
            scale: [1, 1.2, 1],
          }}
          transition={{
            duration: 2,
            delay: star.twinkleDelay,
            repeat: Infinity,
            ease: "easeInOut",
          }}
        />
      ))}

      {/* Constellation lines */}
      {constellations.map((constellation) => (
        <svg
          key={constellation.id}
          className="absolute inset-0 w-full h-full"
          style={{ zIndex: 1 }}
        >
          {constellation.connections.map(([startIdx, endIdx], lineIdx) => {
            const startStar = stars[startIdx];
            const endStar = stars[endIdx];
            
            if (!startStar || !endStar) return null;

            return (
              <motion.line
                key={lineIdx}
                x1={`${startStar.x}%`}
                y1={`${startStar.y}%`}
                x2={`${endStar.x}%`}
                y2={`${endStar.y}%`}
                stroke="rgba(255, 255, 255, 0.3)"
                strokeWidth="1"
                initial={{ pathLength: 0, opacity: 0 }}
                animate={{ pathLength: 1, opacity: 0.3 }}
                transition={{
                  duration: 3,
                  delay: constellation.id * 0.5,
                  ease: "easeInOut",
                }}
              />
            );
          })}
        </svg>
      ))}

      {/* Shooting stars */}
      {Array.from({ length: 3 }, (_, i) => (
        <motion.div
          key={`shooting-${i}`}
          className="absolute w-1 h-1 bg-white rounded-full"
          style={{
            left: `${Math.random() * 100}%`,
            top: `${Math.random() * 100}%`,
          }}
          animate={{
            x: [0, 200],
            y: [0, 200],
            opacity: [0, 1, 0],
          }}
          transition={{
            duration: 2,
            delay: i * 2,
            repeat: Infinity,
            repeatDelay: 5,
            ease: "easeOut",
          }}
        />
      ))}

      {/* Nebula effect */}
      <div className="absolute inset-0 bg-gradient-radial from-transparent via-blue-500/5 to-transparent" />
    </div>
  );
};

export default ConstellationBackground;

