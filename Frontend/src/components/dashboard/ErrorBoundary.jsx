import { Component } from 'react';

/**
 * Error Boundary component for catching and handling component rendering errors
 */
class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { 
      hasError: false, 
      error: null, 
      errorInfo: null,
      retryCount: 0
    };
  }

  static getDerivedStateFromError(error) {
    // Update state so the next render will show the fallback UI
    return { hasError: true };
  }

  componentDidCatch(error, errorInfo) {
    // Log error details for debugging
    console.error('ErrorBoundary caught an error:', error, errorInfo);
    
    this.setState({
      error,
      errorInfo,
      hasError: true
    });

    // Report error to monitoring service if available
    if (this.props.onError) {
      this.props.onError(error, errorInfo);
    }
  }

  handleRetry = () => {
    this.setState(prevState => ({
      hasError: false,
      error: null,
      errorInfo: null,
      retryCount: prevState.retryCount + 1
    }));
  };

  render() {
    if (this.state.hasError) {
      // Custom fallback UI
      if (this.props.fallback) {
        return this.props.fallback(this.state.error, this.handleRetry);
      }

      // Default fallback UI
      return (
        <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-4">
          <div className="flex items-start space-x-3">
            <div className="flex-shrink-0">
              <svg className="w-5 h-5 text-red-600 dark:text-red-400" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="flex-1">
              <h3 className="text-sm font-medium text-red-800 dark:text-red-200">
                {this.props.title || 'Something went wrong'}
              </h3>
              <div className="mt-2 text-sm text-red-700 dark:text-red-300">
                {this.props.showDetails && this.state.error ? (
                  <details className="mt-2">
                    <summary className="cursor-pointer hover:text-red-600 dark:hover:text-red-200">
                      Error details
                    </summary>
                    <pre className="mt-2 text-xs bg-red-100 dark:bg-red-900/40 p-2 rounded overflow-auto">
                      {this.state.error.toString()}
                    </pre>
                  </details>
                ) : (
                  <p>
                    {this.props.message || 'An unexpected error occurred while rendering this component.'}
                  </p>
                )}
              </div>
              {this.props.showRetry !== false && (
                <div className="mt-3">
                  <button
                    onClick={this.handleRetry}
                    className="text-sm bg-red-600 hover:bg-red-700 dark:bg-red-700 dark:hover:bg-red-600 text-white px-3 py-1 rounded transition-colors duration-200"
                  >
                    Try Again
                  </button>
                  {this.state.retryCount > 0 && (
                    <span className="ml-2 text-xs text-red-600 dark:text-red-400">
                      Retry #{this.state.retryCount}
                    </span>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

/**
 * Higher-order component to wrap components with error boundary
 */
export const withErrorBoundary = (Component, errorBoundaryProps = {}) => {
  const WrappedComponent = (props) => (
    <ErrorBoundary {...errorBoundaryProps}>
      <Component {...props} />
    </ErrorBoundary>
  );
  
  WrappedComponent.displayName = `withErrorBoundary(${Component.displayName || Component.name})`;
  return WrappedComponent;
};

/**
 * Specialized error boundary for dashboard sections
 */
export const DashboardSectionErrorBoundary = ({ children, sectionName }) => (
  <ErrorBoundary
    title={`${sectionName} Error`}
    message={`Failed to load the ${sectionName.toLowerCase()} section. This might be due to a temporary issue.`}
    showRetry={true}
    showDetails={import.meta.env.DEV}
  >
    {children}
  </ErrorBoundary>
);

export default ErrorBoundary;