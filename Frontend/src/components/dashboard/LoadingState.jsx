const LoadingState = ({ 
  variant = 'default', 
  size = 'medium', 
  message = 'Loading...', 
  className = '',
  showMessage = true 
}) => {
  const sizeClasses = {
    small: 'w-4 h-4',
    medium: 'w-6 h-6',
    large: 'w-8 h-8'
  };

  const containerClasses = {
    small: 'p-2',
    medium: 'p-4',
    large: 'p-6'
  };

  const textClasses = {
    small: 'text-xs',
    medium: 'text-sm',
    large: 'text-base'
  };

  const spinnerClass = sizeClasses[size] || sizeClasses.medium;
  const containerClass = containerClasses[size] || containerClasses.medium;
  const textClass = textClasses[size] || textClasses.medium;

  // Spinner component
  const Spinner = () => (
    <svg 
      className={`animate-spin ${spinnerClass} text-blue-600 dark:text-blue-400`} 
      fill="none" 
      viewBox="0 0 24 24"
    >
      <circle 
        className="opacity-25" 
        cx="12" 
        cy="12" 
        r="10" 
        stroke="currentColor" 
        strokeWidth="4"
      />
      <path 
        className="opacity-75" 
        fill="currentColor" 
        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
      />
    </svg>
  );

  // Pulse skeleton component
  const PulseSkeleton = () => (
    <div className="animate-pulse space-y-3">
      <div className="h-4 bg-gray-300 dark:bg-gray-600 rounded w-3/4"></div>
      <div className="h-4 bg-gray-300 dark:bg-gray-600 rounded w-1/2"></div>
      <div className="h-4 bg-gray-300 dark:bg-gray-600 rounded w-5/6"></div>
    </div>
  );

  // Dots loading animation
  const DotsLoader = () => (
    <div className="flex space-x-1">
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          className={`${spinnerClass} bg-blue-600 dark:bg-blue-400 rounded-full animate-bounce`}
          style={{ animationDelay: `${i * 0.1}s` }}
        />
      ))}
    </div>
  );

  // Card skeleton for dashboard sections
  const CardSkeleton = () => (
    <div className="animate-pulse">
      <div className="flex items-center space-x-4 mb-4">
        <div className="w-12 h-12 bg-gray-300 dark:bg-gray-600 rounded-full"></div>
        <div className="flex-1 space-y-2">
          <div className="h-4 bg-gray-300 dark:bg-gray-600 rounded w-3/4"></div>
          <div className="h-3 bg-gray-300 dark:bg-gray-600 rounded w-1/2"></div>
        </div>
      </div>
      <div className="space-y-2">
        <div className="h-3 bg-gray-300 dark:bg-gray-600 rounded"></div>
        <div className="h-3 bg-gray-300 dark:bg-gray-600 rounded w-5/6"></div>
        <div className="h-3 bg-gray-300 dark:bg-gray-600 rounded w-4/6"></div>
      </div>
    </div>
  );

  const renderLoadingContent = () => {
    switch (variant) {
      case 'spinner':
        return (
          <div className="flex flex-col items-center justify-center space-y-2">
            <Spinner />
            {showMessage && (
              <p className={`text-gray-600 dark:text-gray-400 ${textClass}`}>
                {message}
              </p>
            )}
          </div>
        );

      case 'skeleton':
        return <PulseSkeleton />;

      case 'dots':
        return (
          <div className="flex flex-col items-center justify-center space-y-3">
            <DotsLoader />
            {showMessage && (
              <p className={`text-gray-600 dark:text-gray-400 ${textClass}`}>
                {message}
              </p>
            )}
          </div>
        );

      case 'card':
        return <CardSkeleton />;

      case 'inline':
        return (
          <div className="flex items-center space-x-2">
            <Spinner />
            {showMessage && (
              <span className={`text-gray-600 dark:text-gray-400 ${textClass}`}>
                {message}
              </span>
            )}
          </div>
        );

      default:
        return (
          <div className="flex flex-col items-center justify-center space-y-2">
            <Spinner />
            {showMessage && (
              <p className={`text-gray-600 dark:text-gray-400 ${textClass}`}>
                {message}
              </p>
            )}
          </div>
        );
    }
  };

  return (
    <div className={`${containerClass} ${className}`}>
      {renderLoadingContent()}
    </div>
  );
};

/**
 * Specialized loading states for different dashboard sections
 */
export const ScoreWheelLoader = ({ size = 'large' }) => (
  <LoadingState 
    variant="spinner" 
    size={size} 
    message="Loading score..." 
    className="flex items-center justify-center h-32"
  />
);

export const ProfileCardLoader = () => (
  <LoadingState 
    variant="card" 
    size="medium" 
    showMessage={false}
    className="h-32"
  />
);

export const ActivityFeedLoader = () => (
  <div className="space-y-3">
    {[...Array(3)].map((_, i) => (
      <div key={i} className="animate-pulse flex items-center space-x-3">
        <div className="w-8 h-8 bg-gray-300 dark:bg-gray-600 rounded-full"></div>
        <div className="flex-1 space-y-1">
          <div className="h-3 bg-gray-300 dark:bg-gray-600 rounded w-3/4"></div>
          <div className="h-2 bg-gray-300 dark:bg-gray-600 rounded w-1/2"></div>
        </div>
      </div>
    ))}
  </div>
);

export const StatsSegmentsLoader = () => (
  <div className="animate-pulse grid grid-cols-2 gap-4">
    {[...Array(4)].map((_, i) => (
      <div key={i} className="space-y-2">
        <div className="h-3 bg-gray-300 dark:bg-gray-600 rounded"></div>
        <div className="h-6 bg-gray-300 dark:bg-gray-600 rounded"></div>
      </div>
    ))}
  </div>
);

export const LeaderboardLoader = () => (
  <div className="space-y-3">
    {[...Array(5)].map((_, i) => (
      <div key={i} className="animate-pulse flex items-center space-x-3">
        <div className="w-6 h-6 bg-gray-300 dark:bg-gray-600 rounded"></div>
        <div className="w-8 h-8 bg-gray-300 dark:bg-gray-600 rounded-full"></div>
        <div className="flex-1 space-y-1">
          <div className="h-3 bg-gray-300 dark:bg-gray-600 rounded w-2/3"></div>
          <div className="h-2 bg-gray-300 dark:bg-gray-600 rounded w-1/3"></div>
        </div>
        <div className="w-12 h-4 bg-gray-300 dark:bg-gray-600 rounded"></div>
      </div>
    ))}
  </div>
);

export default LoadingState;