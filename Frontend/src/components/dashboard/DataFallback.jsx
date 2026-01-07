const DataFallback = ({ 
  type = 'generic',
  title,
  message,
  actionLabel,
  onAction,
  showIcon = true,
  className = '',
  size = 'medium'
}) => {
  const sizeClasses = {
    small: 'p-3 text-sm',
    medium: 'p-4 text-base',
    large: 'p-6 text-lg'
  };

  const iconSizes = {
    small: 'w-8 h-8',
    medium: 'w-12 h-12',
    large: 'w-16 h-16'
  };

  const getIcon = () => {
    const iconClass = `${iconSizes[size]} text-gray-400 dark:text-gray-500 mx-auto`;
    
    switch (type) {
      case 'no-data':
        return (
          <svg className={iconClass} fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
        );
      
      case 'network-error':
        return (
          <svg className={iconClass} fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
          </svg>
        );
      
      case 'empty-state':
        return (
          <svg className={iconClass} fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
          </svg>
        );
      
      case 'user-profile':
        return (
          <svg className={iconClass} fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
          </svg>
        );
      
      case 'repositories':
        return (
          <svg className={iconClass} fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2H5a2 2 0 00-2-2z" />
          </svg>
        );
      
      case 'activity':
        return (
          <svg className={iconClass} fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M13 10V3L4 14h7v7l9-11h-7z" />
          </svg>
        );
      
      case 'leaderboard':
        return (
          <svg className={iconClass} fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
          </svg>
        );
      
      default:
        return (
          <svg className={iconClass} fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
        );
    }
  };

  const getDefaultContent = () => {
    switch (type) {
      case 'no-data':
        return {
          title: title || 'No Data Available',
          message: message || 'There is no data to display at the moment.'
        };
      
      case 'network-error':
        return {
          title: title || 'Connection Error',
          message: message || 'Unable to load data. Please check your internet connection and try again.'
        };
      
      case 'empty-state':
        return {
          title: title || 'Nothing Here Yet',
          message: message || 'This section will be populated once data becomes available.'
        };
      
      case 'user-profile':
        return {
          title: title || 'Profile Not Found',
          message: message || 'Unable to load user profile information.'
        };
      
      case 'repositories':
        return {
          title: title || 'No Repositories',
          message: message || 'No public repositories found for this user.'
        };
      
      case 'activity':
        return {
          title: title || 'No Recent Activity',
          message: message || 'No recent GitHub activity to display.'
        };
      
      case 'leaderboard':
        return {
          title: title || 'Leaderboard Unavailable',
          message: message || 'Ranking data is not available at the moment.'
        };
      
      default:
        return {
          title: title || 'Data Unavailable',
          message: message || 'The requested information is currently unavailable.'
        };
    }
  };

  const content = getDefaultContent();

  return (
    <div className={`flex flex-col items-center justify-center text-center ${sizeClasses[size]} ${className}`}>
      {showIcon && (
        <div className="mb-3">
          {getIcon()}
        </div>
      )}
      
      <h3 className="font-medium text-gray-900 dark:text-gray-100 mb-2">
        {content.title}
      </h3>
      
      <p className="text-gray-600 dark:text-gray-400 mb-4 max-w-sm">
        {content.message}
      </p>
      
      {onAction && actionLabel && (
        <button
          onClick={onAction}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 dark:bg-blue-700 dark:hover:bg-blue-600 text-white text-sm rounded-lg transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 dark:focus:ring-offset-gray-800"
        >
          {actionLabel}
        </button>
      )}
    </div>
  );
};

/**
 * Specialized fallback components for different data types
 */
export const ProfileFallback = ({ onRetry }) => (
  <DataFallback
    type="user-profile"
    actionLabel="Retry"
    onAction={onRetry}
    size="medium"
  />
);

export const RepositoriesFallback = ({ onRetry }) => (
  <DataFallback
    type="repositories"
    actionLabel="Refresh"
    onAction={onRetry}
    size="medium"
  />
);

export const ActivityFallback = ({ onRetry }) => (
  <DataFallback
    type="activity"
    message="Your GitHub activity will appear here once available."
    actionLabel="Refresh Activity"
    onAction={onRetry}
    size="medium"
  />
);

export const LeaderboardFallback = ({ onRetry }) => (
  <DataFallback
    type="leaderboard"
    message="Ranking information is currently unavailable. Please try again later."
    actionLabel="Retry"
    onAction={onRetry}
    size="medium"
  />
);

export const NetworkErrorFallback = ({ onRetry }) => (
  <DataFallback
    type="network-error"
    actionLabel="Try Again"
    onAction={onRetry}
    size="medium"
  />
);

export const EmptyStateFallback = ({ title, message, actionLabel, onAction }) => (
  <DataFallback
    type="empty-state"
    title={title}
    message={message}
    actionLabel={actionLabel}
    onAction={onAction}
    size="medium"
  />
);

/**
 * Higher-order component to add fallback handling to components
 */
export const withDataFallback = (Component, fallbackProps = {}) => {
  const WrappedComponent = ({ data, loading, error, ...props }) => {
    if (loading) {
      return props.loadingComponent || <div>Loading...</div>;
    }
    
    if (error) {
      return (
        <DataFallback
          type="network-error"
          {...fallbackProps}
          onAction={props.onRetry}
        />
      );
    }
    
    if (!data || (Array.isArray(data) && data.length === 0)) {
      return (
        <DataFallback
          type="no-data"
          {...fallbackProps}
          onAction={props.onRetry}
        />
      );
    }
    
    return <Component data={data} {...props} />;
  };
  
  WrappedComponent.displayName = `withDataFallback(${Component.displayName || Component.name})`;
  return WrappedComponent;
};

export default DataFallback;