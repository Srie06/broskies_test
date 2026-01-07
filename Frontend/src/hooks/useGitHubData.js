import { useState, useEffect, useCallback } from 'react';
import githubDataService from '../services/githubDataService.js';

/**
 * Custom hook for managing GitHub data fetching and state
 * @param {string} username - GitHub username
 * @param {Object} options - Hook options
 * @returns {Object} GitHub data state and actions
 */
export const useGitHubData = (username, options = {}) => {
  const {
    autoFetch = true,
    includeActivity = true,
    includeLanguageAnalysis = true,
    refreshInterval = null, // Set to number of ms for auto-refresh
    maxRetries = 3,
    retryDelay = 1000
  } = options;

  // State management
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [lastUpdated, setLastUpdated] = useState(null);
  const [refreshing, setRefreshing] = useState(false);
  const [retryCount, setRetryCount] = useState(0);

  // Retry mechanism with exponential backoff
  const executeWithRetry = useCallback(async (operation, attempt = 0) => {
    try {
      const result = await operation();
      setRetryCount(0); // Reset retry count on success
      return result;
    } catch (err) {
      if (attempt < maxRetries) {
        const delay = retryDelay * Math.pow(2, attempt);
        console.warn(`Operation failed, retrying in ${delay}ms. Attempt ${attempt + 1}/${maxRetries}`);
        
        setRetryCount(attempt + 1);
        
        await new Promise(resolve => setTimeout(resolve, delay));
        return executeWithRetry(operation, attempt + 1);
      } else {
        setRetryCount(maxRetries);
        throw err;
      }
    }
  }, [maxRetries, retryDelay]);

  // Fetch user data with retry logic
  const fetchData = useCallback(async (forceRefresh = false) => {
    if (!username) {
      setError('Username is required');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const userData = await executeWithRetry(async () => {
        return await githubDataService.fetchUserData(username, {
          forceRefresh,
          includeActivity,
          includeLanguageAnalysis
        });
      });

      setData(userData);
      setLastUpdated(new Date().toISOString());
      setError(null);
    } catch (err) {
      console.error('Error fetching GitHub data:', err);
      
      // Provide more specific error messages
      let errorMessage = 'Failed to fetch GitHub data';
      
      if (err.message.includes('Network error')) {
        errorMessage = 'Network connection failed. Please check your internet connection.';
      } else if (err.message.includes('Rate limit')) {
        errorMessage = 'GitHub API rate limit exceeded. Please try again later.';
      } else if (err.message.includes('not found')) {
        errorMessage = `User "${username}" not found on GitHub.`;
      } else if (err.message.includes('Authentication')) {
        errorMessage = 'GitHub authentication failed. Please check your access token.';
      } else if (err.message) {
        errorMessage = err.message;
      }
      
      setError(errorMessage);
      setData(null);
    } finally {
      setLoading(false);
    }
  }, [username, includeActivity, includeLanguageAnalysis, executeWithRetry]);

  // Refresh data (force refresh) with enhanced error handling
  const refreshData = useCallback(async () => {
    if (!username) return;

    setRefreshing(true);
    setError(null);
    
    try {
      await executeWithRetry(async () => {
        await githubDataService.refreshUserData(username, true);
      });
      
      await fetchData(true);
    } catch (err) {
      console.error('Error refreshing data:', err);
      
      let errorMessage = 'Failed to refresh data';
      
      if (err.message.includes('Network error')) {
        errorMessage = 'Unable to refresh data due to network issues.';
      } else if (err.message.includes('Rate limit')) {
        errorMessage = 'Rate limit exceeded. Please wait before refreshing again.';
      } else if (err.message) {
        errorMessage = err.message;
      }
      
      setError(errorMessage);
    } finally {
      setRefreshing(false);
    }
  }, [username, fetchData, executeWithRetry]);

  // Check if data is outdated
  const isDataOutdated = useCallback(() => {
    if (!username) return false;
    return githubDataService.isDataOutdated(username);
  }, [username]);

  // Clear data and reset state
  const clearData = useCallback(() => {
    setData(null);
    setError(null);
    setLastUpdated(null);
    setRetryCount(0);
    if (username) {
      githubDataService.clearUserCache(username);
    }
  }, [username]);

  // Reset error state
  const clearError = useCallback(() => {
    setError(null);
    setRetryCount(0);
  }, []);

  // Manual retry function
  const retry = useCallback(async () => {
    if (retryCount >= maxRetries) {
      setError('Maximum retry attempts exceeded. Please try again later.');
      return;
    }
    
    await fetchData(true);
  }, [fetchData, retryCount, maxRetries]);

  // Auto-fetch on mount and username change
  useEffect(() => {
    if (autoFetch && username) {
      fetchData();
    }
  }, [autoFetch, username, fetchData]);

  // Auto-refresh interval
  useEffect(() => {
    if (!refreshInterval || !username) return;

    const interval = setInterval(() => {
      if (isDataOutdated() && !loading && !refreshing) {
        fetchData(true);
      }
    }, refreshInterval);

    return () => clearInterval(interval);
  }, [refreshInterval, username, fetchData, isDataOutdated, loading, refreshing]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      // Clear any pending timeouts or intervals
    };
  }, []);

  return {
    // Data state
    data,
    loading,
    error,
    lastUpdated,
    refreshing,
    retryCount,

    // Actions
    fetchData,
    refreshData,
    clearData,
    clearError,
    retry,
    
    // Utilities
    isDataOutdated: isDataOutdated(),
    canRetry: retryCount < maxRetries,
    hasExceededRetries: retryCount >= maxRetries,
    
    // Derived data for convenience
    userProfile: data?.userProfile || null,
    repositories: data?.repositories || [],
    repositoryAnalysis: data?.repositoryAnalysis || null,
    languageAnalysis: data?.languageAnalysis || null,
    activityFeed: data?.activityFeed || [],
    scanResults: data?.scanResults || null
  };
};

/**
 * Hook for fetching user profile data only (lightweight)
 * @param {string} username - GitHub username
 * @returns {Object} User profile state and actions
 */
export const useGitHubProfile = (username) => {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchProfile = useCallback(async () => {
    if (!username) {
      setError('Username is required');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const userProfile = await githubDataService.getUserProfile(username);
      setProfile(userProfile);
      setError(null);
    } catch (err) {
      console.error('Error fetching GitHub profile:', err);
      setError(err.message || 'Failed to fetch GitHub profile');
      setProfile(null);
    } finally {
      setLoading(false);
    }
  }, [username]);

  useEffect(() => {
    if (username) {
      fetchProfile();
    }
  }, [username, fetchProfile]);

  return {
    profile,
    loading,
    error,
    fetchProfile
  };
};

/**
 * Hook for fetching repository analysis data only
 * @param {string} username - GitHub username
 * @returns {Object} Repository analysis state and actions
 */
export const useGitHubRepositories = (username) => {
  const [repositories, setRepositories] = useState([]);
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchRepositories = useCallback(async () => {
    if (!username) {
      setError('Username is required');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const repoData = await githubDataService.getRepositoryAnalysis(username);
      setRepositories(repoData.repositories);
      setAnalysis(repoData.analysis);
      setError(null);
    } catch (err) {
      console.error('Error fetching repositories:', err);
      setError(err.message || 'Failed to fetch repositories');
      setRepositories([]);
      setAnalysis(null);
    } finally {
      setLoading(false);
    }
  }, [username]);

  useEffect(() => {
    if (username) {
      fetchRepositories();
    }
  }, [username, fetchRepositories]);

  return {
    repositories,
    analysis,
    loading,
    error,
    fetchRepositories
  };
};

/**
 * Hook for fetching activity feed data only
 * @param {string} username - GitHub username
 * @returns {Object} Activity feed state and actions
 */
export const useGitHubActivity = (username) => {
  const [activities, setActivities] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchActivity = useCallback(async () => {
    if (!username) {
      setError('Username is required');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const activityFeed = await githubDataService.getActivityFeed(username);
      setActivities(activityFeed);
      setError(null);
    } catch (err) {
      console.error('Error fetching activity:', err);
      setError(err.message || 'Failed to fetch activity');
      setActivities([]);
    } finally {
      setLoading(false);
    }
  }, [username]);

  useEffect(() => {
    if (username) {
      fetchActivity();
    }
  }, [username, fetchActivity]);

  return {
    activities,
    loading,
    error,
    fetchActivity
  };
};

export default useGitHubData;