// ScoreWheel component for displaying developer scores with circular progress indicator
import { useMemo } from 'react';

const ScoreWheel = ({ 
  score = 0, 
  size = 'medium', 
  showLabel = true,
  className = '' 
}) => {
  // Validate and memoize score to be between 0 and 100
  const normalizedScore = useMemo(() => Math.max(0, Math.min(100, score)), [score]);
  
  // Memoize size configuration for performance
  const sizeConfig = useMemo(() => ({
    small: {
      width: 80,
      height: 80,
      strokeWidth: 6,
      radius: 34,
      fontSize: 'text-lg',
      labelSize: 'text-xs'
    },
    medium: {
      width: 120,
      height: 120,
      strokeWidth: 8,
      radius: 52,
      fontSize: 'text-2xl',
      labelSize: 'text-sm'
    },
    large: {
      width: 160,
      height: 160,
      strokeWidth: 10,
      radius: 70,
      fontSize: 'text-3xl',
      labelSize: 'text-base'
    }
  }), []);

  // Memoize calculated values
  const config = useMemo(() => sizeConfig[size] || sizeConfig.medium, [sizeConfig, size]);
  const { width, height, strokeWidth, radius, fontSize, labelSize } = config;
  
  // Memoize circle calculations
  const circleProps = useMemo(() => {
    const circumference = 2 * Math.PI * radius;
    const strokeDasharray = circumference;
    const strokeDashoffset = circumference - (normalizedScore / 100) * circumference;
    
    return { circumference, strokeDasharray, strokeDashoffset };
  }, [radius, normalizedScore]);
  
  // Memoize color calculations for performance
  const { scoreColor, gradientClass } = useMemo(() => {
    const getScoreColor = (score) => {
      if (score >= 90) return '#7ADB78'; // color-4 - Excellent
      if (score >= 80) return '#858DFF'; // color-5 - Very Good
      if (score >= 70) return '#FFC876'; // color-2 - Good
      if (score >= 60) return '#FF98E2'; // color-6 - Fair
      if (score >= 40) return '#AC6AFF'; // color-1 - Below Average
      if (score >= 20) return '#FF776F'; // color-3 - Poor
      return '#FF776F'; // color-3 - Very Poor
    };

    const getScoreGradient = (score) => {
      if (score >= 90) return 'from-color-4/20 to-color-4/40';
      if (score >= 80) return 'from-color-5/20 to-color-5/40';
      if (score >= 70) return 'from-color-2/20 to-color-2/40';
      if (score >= 60) return 'from-color-6/20 to-color-6/40';
      if (score >= 40) return 'from-color-1/20 to-color-1/40';
      if (score >= 20) return 'from-color-3/20 to-color-3/40';
      return 'from-color-3/20 to-color-3/40';
    };

    return {
      scoreColor: getScoreColor(normalizedScore),
      gradientClass: getScoreGradient(normalizedScore)
    };
  }, [normalizedScore]);

  return (
    <div className={`flex flex-col items-center justify-center gpu-accelerated ${className}`}>
      <div className="relative" style={{ width, height }}>
        <svg
          width={width}
          height={height}
          viewBox={`0 0 ${width} ${height}`}
          className="transform -rotate-90 will-change-transform"
        >
          {/* Background circle */}
          <circle
            cx={width / 2}
            cy={height / 2}
            r={radius}
            stroke="currentColor"
            strokeWidth={strokeWidth}
            fill="transparent"
            className="opacity-20 text-n-6"
          />
          
          {/* Progress circle */}
          <circle
            cx={width / 2}
            cy={height / 2}
            r={radius}
            stroke={scoreColor}
            strokeWidth={strokeWidth}
            fill="transparent"
            strokeDasharray={circleProps.strokeDasharray}
            strokeDashoffset={circleProps.strokeDashoffset}
            strokeLinecap="round"
            className="transition-all duration-1000 ease-out will-change-transform"
            style={{
              filter: 'drop-shadow(0 0 6px rgba(0, 0, 0, 0.1))'
            }}
          />
        </svg>
        
        {/* Score text in center */}
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className={`font-bold text-n-1 ${fontSize} will-change-opacity`}>
            {Math.round(normalizedScore)}
          </span>
          {showLabel && (
            <span className={`text-n-3 font-medium ${labelSize}`}>
              Score
            </span>
          )}
        </div>
        
        {/* Optional gradient background for enhanced visual appeal */}
        <div 
          className={`absolute inset-0 bg-gradient-to-br ${gradientClass} opacity-5 rounded-full pointer-events-none`} 
          style={{ width, height }} 
        />
      </div>
    </div>
  );
};

export default ScoreWheel;