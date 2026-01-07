import { githubAPI, scanAPI } from './githubAPI.js';
import { 
  processRepositoryData, 
  analyzeLanguageDistribution, 
  processActivityFeed,
  isValidGitHubUsername 
} from './dataProcessor.js';

/**
 * GitHub Data Service - High-level service for fetching and processing GitHub data
 */
class GitHubDataService {
  constructor() {
    this.cache = new Map();
    this.cacheTimeout = 5 * 60 * 1000; // 5 minutes
  }

  /**
   * Get cached data if available and not expired
   * @param {string} key - Cache key
   * @returns {any|null} Cached data or null
   */
  getCachedData(key) {
    const cached = this.cache.get(key);
    if (cached && Date.now() - cached.timestamp < this.cacheTimeout) {
      return cached.data;
    }
    return null;
  }

  /**
   * Set data in cache
   * @param {string} key - Cache key
   * @param {any} data - Data to cache
   */
  setCachedData(key, data) {
    this.cache.set(key, {
      data,
      timestamp: Date.now()
    });
  }

  /**
   * Fetch comprehensive user data including profile, repositories, and activity
   * @param {string} username - GitHub username
   * @param {Object} options - Options for data fetching
   * @returns {Promise<Object>} Complete user data
   */
  async fetchUserData(username, options = {}) {
    const { forceRefresh = false, includeActivity = true, includeLanguageAnalysis = true } = options;

    if (!isValidGitHubUsername(username)) {
      throw new Error('Invalid GitHub username format');
    }

    const cacheKey = `user_data_${username}`;
    
    // Return cached data if available and not forcing refresh
    if (!forceRefresh) {
      const cached = this.getCachedData(cacheKey);
      if (cached) {
        return cached;
      }
    }

    try {
      // Fetch user profile
      const userProfile = await githubAPI.getUserInfo(username);
      
      // Fetch repositories
      const repositories = await githubAPI.getUserRepositories(username);
      
      // Process repository data
      const repositoryAnalysis = processRepositoryData(repositories);

      // Fetch detailed language analysis if requested
      let languageAnalysis = null;
      if (includeLanguageAnalysis && repositories.length > 0) {
        languageAnalysis = await this.fetchLanguageAnalysis(username, repositories.slice(0, 10));
      }

      // Fetch activity feed if requested
      let activityFeed = [];
      if (includeActivity) {
        try {
          const events = await githubAPI.getUserActivity(username);
          activityFeed = processActivityFeed(events);
        } catch (error) {
          console.warn('Failed to fetch activity feed:', error);
          // Continue without activity feed
        }
      }

      // Try to get scan results from backend
      let scanResults = null;
      try {
        scanResults = await scanAPI.getScanResults(username);
      } catch (error) {
        console.warn('No scan results available:', error);
        // Continue without scan results
      }

      const userData = {
        userProfile,
        repositories,
        repositoryAnalysis,
        languageAnalysis,
        activityFeed,
        scanResults,
        lastUpdated: new Date().toISOString()
      };

      // Cache the result
      this.setCachedData(cacheKey, userData);

      return userData;
    } catch (error) {
      console.error('Error fetching user data:', error);
      throw new Error(`Failed to fetch data for user ${username}: ${error.message}`);
    }
  }

  /**
   * Fetch detailed language analysis for repositories
   * @param {string} username - GitHub username
   * @param {Array} repositories - Array of repository objects
   * @returns {Promise<Object>} Language analysis data
   */
  async fetchLanguageAnalysis(username, repositories) {
    const languageData = {};
    const promises = repositories.map(async (repo) => {
      try {
        const languages = await githubAPI.getRepositoryLanguages(username, repo.name);
        Object.entries(languages).forEach(([lang, bytes]) => {
          languageData[lang] = (languageData[lang] || 0) + bytes;
        });
      } catch (error) {
        console.warn(`Failed to fetch languages for ${repo.name}:`, error);
      }
    });

    await Promise.allSettled(promises);
    return analyzeLanguageDistribution(languageData);
  }

  /**
   * Refresh user data by triggering a backend rescan
   * @param {string} username - GitHub username
   * @param {boolean} forceRefresh - Force refresh even if recent data exists
   * @returns {Promise<Object>} Rescan response
   */
  async refreshUserData(username, forceRefresh = true) {
    if (!isValidGitHubUsername(username)) {
      throw new Error('Invalid GitHub username format');
    }

    try {
      // Clear cache for this user
      const cacheKey = `user_data_${username}`;
      this.cache.delete(cacheKey);

      // Trigger backend rescan
      const rescanResponse = await scanAPI.triggerRescan(username, forceRefresh);
      
      return {
        success: true,
        message: 'Data refresh initiated',
        scanId: rescanResponse.scanId,
        estimatedTime: rescanResponse.estimatedTime
      };
    } catch (error) {
      console.error('Error refreshing user data:', error);
      throw new Error(`Failed to refresh data for user ${username}: ${error.message}`);
    }
  }

  /**
   * Get user profile data only (lightweight)
   * @param {string} username - GitHub username
   * @returns {Promise<Object>} User profile data
   */
  async getUserProfile(username) {
    if (!isValidGitHubUsername(username)) {
      throw new Error('Invalid GitHub username format');
    }

    const cacheKey = `profile_${username}`;
    const cached = this.getCachedData(cacheKey);
    if (cached) {
      return cached;
    }

    try {
      const userProfile = await githubAPI.getUserInfo(username);
      this.setCachedData(cacheKey, userProfile);
      return userProfile;
    } catch (error) {
      console.error('Error fetching user profile:', error);
      throw new Error(`Failed to fetch profile for user ${username}: ${error.message}`);
    }
  }

  /**
   * Get repository analysis data only
   * @param {string} username - GitHub username
   * @returns {Promise<Object>} Repository analysis data
   */
  async getRepositoryAnalysis(username) {
    if (!isValidGitHubUsername(username)) {
      throw new Error('Invalid GitHub username format');
    }

    const cacheKey = `repos_${username}`;
    const cached = this.getCachedData(cacheKey);
    if (cached) {
      return cached;
    }

    try {
      const repositories = await githubAPI.getUserRepositories(username);
      const analysis = processRepositoryData(repositories);
      
      const result = {
        repositories,
        analysis,
        lastUpdated: new Date().toISOString()
      };

      this.setCachedData(cacheKey, result);
      return result;
    } catch (error) {
      console.error('Error fetching repository analysis:', error);
      throw new Error(`Failed to fetch repositories for user ${username}: ${error.message}`);
    }
  }

  /**
   * Get activity feed data only
   * @param {string} username - GitHub username
   * @returns {Promise<Array>} Activity feed data
   */
  async getActivityFeed(username) {
    if (!isValidGitHubUsername(username)) {
      throw new Error('Invalid GitHub username format');
    }

    const cacheKey = `activity_${username}`;
    const cached = this.getCachedData(cacheKey);
    if (cached) {
      return cached;
    }

    try {
      const events = await githubAPI.getUserActivity(username);
      const activityFeed = processActivityFeed(events);
      
      this.setCachedData(cacheKey, activityFeed);
      return activityFeed;
    } catch (error) {
      console.error('Error fetching activity feed:', error);
      throw new Error(`Failed to fetch activity for user ${username}: ${error.message}`);
    }
  }

  /**
   * Check if data is outdated and needs refresh
   * @param {string} username - GitHub username
   * @param {number} maxAge - Maximum age in milliseconds (default: 1 hour)
   * @returns {boolean} Whether data needs refresh
   */
  isDataOutdated(username, maxAge = 60 * 60 * 1000) {
    const cacheKey = `user_data_${username}`;
    const cached = this.cache.get(cacheKey);
    
    if (!cached) return true;
    
    return Date.now() - cached.timestamp > maxAge;
  }

  /**
   * Clear all cached data
   */
  clearCache() {
    this.cache.clear();
  }

  /**
   * Clear cached data for specific user
   * @param {string} username - GitHub username
   */
  clearUserCache(username) {
    const keysToDelete = [];
    for (const key of this.cache.keys()) {
      if (key.includes(username)) {
        keysToDelete.push(key);
      }
    }
    keysToDelete.forEach(key => this.cache.delete(key));
  }
}

// Create and export singleton instance
const githubDataService = new GitHubDataService();
export default githubDataService;