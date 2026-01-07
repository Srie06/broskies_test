import { useState, useCallback } from 'react';

/**
 * Retry handler component for managing failed operations with exponential backoff
 */
const RetryHandler = ({ 
  children, 
  onRetry, 
  maxRetries = 3, 
  initialDelay = 1000,
  backoffMultiplier = 2,
  showRetryButton = true,
  autoRetry = false,
  className = ''
}) => {
  const [retryCount, setRetryCount] = useState(0);
  const [isRetrying, setIsRetrying] = useState(false);
  const [lastError, setLastError] = useState(null);

  const calculateDelay = useCallback((attempt) => {
    return initialDelay * Math.pow(backoffMultiplier, attempt);
  }, [initialDelay, backoffMultiplier]);

  const handleRetry = useCallback(async () => {
    if (retryCount >= maxRetries) {
      return;
    }

    setIsRetrying(true);
    
    try {
      const delay = calculateDelay(retryCount);
      
      // Add delay for exponential backoff
      if (delay > 0) {
        await new Promise(resolve => setTimeout(resolve, delay));
      }

      await onRetry();
      setRetryCount(0);
      setLastError(null);
    } catch (error) {
      console.error(`Retry attempt ${retryCount + 1} failed:`, error);
      setRetryCount(prev => prev + 1);
      setLastError(error);
      
      // Auto-retry if enabled and not exceeded max retries
      if (autoRetry && retryCount + 1 < maxRetries) {
        setTimeout(() => {
          handleRetry();
        }, calculateDelay(retryCount + 1));
      }
    } finally {
      setIsRetrying(false);
    }
  }, [retryCount, maxRetries, onRetry, calculateDelay, autoRetry]);

  const canRetry = retryCount < maxRetries;
  const hasExceededRetries = retryCount >= maxRetries;

  return (
    <div className={className}>
      {children}
      
      {lastError && (
        <div className="mt-4 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <div className="flex items-start space-x-2">
            <svg className="w-5 h-5 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
            </svg>
            <div className="flex-1">
              <p className="text-sm text-red-800 dark:text-red-200">
                {lastError.message || 'An error occurred'}
              </p>
              
              {retryCount > 0 && (
                <p className="text-xs text-red-600 dark:text-red-400 mt-1">
                  Retry attempt {retryCount} of {maxRetries}
                </p>
              )}
              
              {hasExceededRetries && (
                <p className="text-xs text-red-600 dark:text-red-400 mt-1">
                  Maximum retry attempts exceeded. Please try again later.
                </p>
              )}
              
              {showRetryButton && canRetry && (
                <div className="mt-2 flex items-center space-x-2">
                  <button
                    onClick={handleRetry}
                    disabled={isRetrying}
                    className="text-xs bg-red-600 hover:bg-red-700 dark:bg-red-700 dark:hover:bg-red-600 text-white px-2 py-1 rounded transition-colors duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {isRetrying ? 'Retrying...' : 'Try Again'}
                  </button>
                  
                  {retryCount > 0 && (
                    <span className="text-xs text-red-600 dark:text-red-400">
                      Next retry in {Math.round(calculateDelay(retryCount) / 1000)}s
                    </span>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

/**
 * Hook for managing retry logic in components
 */
export const useRetry = (operation, options = {}) => {
  const {
    maxRetries = 3,
    initialDelay = 1000,
    backoffMultiplier = 2,
    autoRetry = false
  } = options;

  const [retryCount, setRetryCount] = useState(0);
  const [isRetrying, setIsRetrying] = useState(false);
  const [error, setError] = useState(null);

  const calculateDelay = useCallback((attempt) => {
    return initialDelay * Math.pow(backoffMultiplier, attempt);
  }, [initialDelay, backoffMultiplier]);

  const execute = useCallback(async (...args) => {
    setError(null);
    
    const attemptOperation = async (attempt = 0) => {
      try {
        const result = await operation(...args);
        setRetryCount(0);
        setError(null);
        return result;
      } catch (err) {
        console.error(`Operation attempt ${attempt + 1} failed:`, err);
        setError(err);
        
        if (attempt < maxRetries) {
          setRetryCount(attempt + 1);
          
          if (autoRetry) {
            const delay = calculateDelay(attempt);
            await new Promise(resolve => setTimeout(resolve, delay));
            return attemptOperation(attempt + 1);
          } else {
            throw err;
          }
        } else {
          setRetryCount(maxRetries);
          throw err;
        }
      }
    };

    return attemptOperation();
  }, [operation, maxRetries, autoRetry, calculateDelay]);

  const retry = useCallback(async (...args) => {
    if (retryCount >= maxRetries) {
      throw new Error('Maximum retry attempts exceeded');
    }

    setIsRetrying(true);
    
    try {
      const delay = calculateDelay(retryCount);
      if (delay > 0) {
        await new Promise(resolve => setTimeout(resolve, delay));
      }
      
      const result = await operation(...args);
      setRetryCount(0);
      setError(null);
      return result;
    } catch (err) {
      setRetryCount(prev => prev + 1);
      setError(err);
      throw err;
    } finally {
      setIsRetrying(false);
    }
  }, [operation, retryCount, maxRetries, calculateDelay]);

  const reset = useCallback(() => {
    setRetryCount(0);
    setError(null);
    setIsRetrying(false);
  }, []);

  return {
    execute,
    retry,
    reset,
    retryCount,
    isRetrying,
    error,
    canRetry: retryCount < maxRetries,
    hasExceededRetries: retryCount >= maxRetries
  };
};

/**
 * Higher-order component to add retry functionality to any component
 */
export const withRetry = (Component, retryOptions = {}) => {
  const WrappedComponent = (props) => {
    const retryHandler = useRetry(props.operation || (() => Promise.resolve()), retryOptions);
    
    return (
      <Component 
        {...props} 
        retryHandler={retryHandler}
      />
    );
  };
  
  WrappedComponent.displayName = `withRetry(${Component.displayName || Component.name})`;
  return WrappedComponent;
};

export default RetryHandler;