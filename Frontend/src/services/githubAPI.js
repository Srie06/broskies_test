import axios from 'axios';

// GitHub API configuration
const GITHUB_API_BASE = 'https://api.github.com';
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

// Retry configuration
const RETRY_CONFIG = {
  maxRetries: 3,
  initialDelay: 1000,
  backoffMultiplier: 2,
  retryableStatusCodes: [408, 429, 500, 502, 503, 504]
};

// Create axios instance for GitHub API
const githubApi = axios.create({
  baseURL: GITHUB_API_BASE,
  timeout: 10000, // 10 second timeout
  headers: {
    'Accept': 'application/vnd.github.v3+json'
    // Note: User-Agent header cannot be set in browser environments for security reasons
  }
});

// Create axios instance for backend API
const backendApi = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000, // 15 second timeout
  headers: {
    'Content-Type': 'application/json',
  }
});

// Retry function with exponential backoff
const retryWithBackoff = async (fn, retries = RETRY_CONFIG.maxRetries) => {
  try {
    return await fn();
  } catch (error) {
    if (retries > 0 && shouldRetry(error)) {
      const delay = RETRY_CONFIG.initialDelay * Math.pow(RETRY_CONFIG.backoffMultiplier, RETRY_CONFIG.maxRetries - retries);
      console.warn(`Request failed, retrying in ${delay}ms. Retries left: ${retries - 1}`);
      
      await new Promise(resolve => setTimeout(resolve, delay));
      return retryWithBackoff(fn, retries - 1);
    }
    throw error;
  }
};

// Check if error should trigger a retry
const shouldRetry = (error) => {
  if (!error.response) {
    // Network errors should be retried
    return true;
  }
  
  const status = error.response.status;
  return RETRY_CONFIG.retryableStatusCodes.includes(status);
};

// Enhanced error handler
const handleApiError = (error, context = '') => {
  if (!error.response) {
    // Network error
    throw new Error(`Network error${context ? ` (${context})` : ''}: Please check your internet connection`);
  }
  
  const { status, data } = error.response;
  
  switch (status) {
    case 401:
      throw new Error(`Authentication failed${context ? ` (${context})` : ''}: Invalid or expired token`);
    case 403:
      if (data?.message?.includes('rate limit')) {
        throw new Error(`Rate limit exceeded${context ? ` (${context})` : ''}: Please try again later`);
      }
      throw new Error(`Access forbidden${context ? ` (${context})` : ''}: Insufficient permissions`);
    case 404:
      throw new Error(`Resource not found${context ? ` (${context})` : ''}: The requested data does not exist`);
    case 422:
      throw new Error(`Invalid request${context ? ` (${context})` : ''}: ${data?.message || 'Validation failed'}`);
    case 429:
      throw new Error(`Too many requests${context ? ` (${context})` : ''}: Please wait before trying again`);
    case 500:
    case 502:
    case 503:
    case 504:
      throw new Error(`Server error${context ? ` (${context})` : ''}: Please try again later`);
    default:
      throw new Error(`Request failed${context ? ` (${context})` : ''}: ${data?.message || error.message}`);
  }
};

// Add auth token to backend requests
backendApi.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Add response interceptor for error handling
githubApi.interceptors.response.use(
  (response) => response,
  (error) => {
    // Only log GitHub API errors, not network errors to external APIs
    if (error.config?.baseURL?.includes('api.github.com')) {
      console.error('GitHub API Error:', error);
    }
    return Promise.reject(error);
  }
);

backendApi.interceptors.response.use(
  (response) => response,
  (error) => {
    // Only log backend errors if they're not connection refused (expected when backend is down)
    if (error.code !== 'ERR_NETWORK' && error.code !== 'ECONNREFUSED') {
      console.error('Backend API Error:', error);
    }
    return Promise.reject(error);
  }
);

// GitHub API service functions
export const githubAPI = {
  /**
   * Fetch GitHub user information
   * @param {string} username - GitHub username
   * @returns {Promise<Object>} User profile data
   */
  async getUserInfo(username) {
    return retryWithBackoff(async () => {
      try {
        const response = await githubApi.get(`/users/${username}`);
        return {
          githubUsername: response.data.login,
          name: response.data.name,
          avatarUrl: response.data.avatar_url,
          bio: response.data.bio,
          location: response.data.location,
          company: response.data.company,
          blog: response.data.blog,
          publicRepos: response.data.public_repos,
          followers: response.data.followers,
          following: response.data.following,
          createdAt: response.data.created_at,
          updatedAt: response.data.updated_at
        };
      } catch (error) {
        handleApiError(error, `fetching user info for ${username}`);
      }
    });
  },

  /**
   * Fetch user's public repositories
   * @param {string} username - GitHub username
   * @param {number} page - Page number for pagination
   * @param {number} perPage - Number of repos per page
   * @returns {Promise<Array>} Array of repository objects
   */
  async getUserRepositories(username, page = 1, perPage = 100) {
    return retryWithBackoff(async () => {
      try {
        const response = await githubApi.get(`/users/${username}/repos`, {
          params: {
            type: 'public',
            sort: 'updated',
            direction: 'desc',
            page,
            per_page: perPage
          }
        });
        return response.data;
      } catch (error) {
        handleApiError(error, `fetching repositories for ${username}`);
      }
    });
  },

  /**
   * Fetch user's recent activity/events
   * @param {string} username - GitHub username
   * @param {number} page - Page number for pagination
   * @returns {Promise<Array>} Array of activity events
   */
  async getUserActivity(username, page = 1) {
    return retryWithBackoff(async () => {
      try {
        const response = await githubApi.get(`/users/${username}/events/public`, {
          params: {
            page,
            per_page: 30
          }
        });
        return response.data;
      } catch (error) {
        handleApiError(error, `fetching activity for ${username}`);
      }
    });
  },

  /**
   * Fetch repository languages
   * @param {string} owner - Repository owner
   * @param {string} repo - Repository name
   * @returns {Promise<Object>} Languages object with byte counts
   */
  async getRepositoryLanguages(owner, repo) {
    return retryWithBackoff(async () => {
      try {
        const response = await githubApi.get(`/repos/${owner}/${repo}/languages`);
        return response.data;
      } catch (error) {
        console.warn(`Failed to fetch languages for ${owner}/${repo}:`, error);
        return {};
      }
    });
  },

  /**
   * Check GitHub API rate limit status
   * @returns {Promise<Object>} Rate limit information
   */
  async getRateLimitStatus() {
    try {
      const response = await githubApi.get('/rate_limit');
      return response.data;
    } catch (error) {
      console.warn('Failed to fetch rate limit status:', error);
      return null;
    }
  }
};

// Backend API service functions for scan data
export const scanAPI = {
  /**
   * Get scan results from backend
   * @param {string} userId - User ID or username
   * @returns {Promise<Object>} Scan results data
   */
  async getScanResults(userId) {
    return retryWithBackoff(async () => {
      try {
        // Try authenticated endpoint first
        const response = await backendApi.get(`/scan/results/${userId}`);
        return response.data;
      } catch (error) {
        // Fallback to external results if authenticated fails
        if (error.response?.status === 401 || error.response?.status === 403) {
          try {
            const externalResponse = await backendApi.get(`/scan/external-results/${userId}`);
            return externalResponse.data;
          } catch (externalError) {
            handleApiError(externalError, 'fetching external scan results');
          }
        }
        handleApiError(error, 'fetching scan results');
      }
    });
  },

  /**
   * Trigger a rescan for user data
   * @param {string} username - GitHub username
   * @param {boolean} forceRefresh - Force refresh even if recent data exists
   * @returns {Promise<Object>} Scan initiation response
   */
  async triggerRescan(username, forceRefresh = false) {
    return retryWithBackoff(async () => {
      try {
        const response = await backendApi.get(`/api/scan/quick-scan/${username}`, {
          params: { force_refresh: forceRefresh }
        });
        return response.data;
      } catch (error) {
        handleApiError(error, 'triggering rescan');
      }
    });
  },

  /**
   * Get scan progress for ongoing scans
   * @param {string} scanId - Scan ID
   * @returns {Promise<Object>} Scan progress data
   */
  async getScanProgress(scanId) {
    return retryWithBackoff(async () => {
      try {
        const response = await backendApi.get(`/scan/progress/${scanId}`);
        return response.data;
      } catch (error) {
        handleApiError(error, 'fetching scan progress');
      }
    });
  }
};

export default { githubAPI, scanAPI };