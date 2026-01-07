/**
 * Language and Tech Stack Service
 * Handles API calls for language statistics and tech stack data
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class LanguageService {
  /**
   * Get language statistics for a specific user
   * @param {string} username - GitHub username
   * @returns {Promise<Object>} Language statistics
   */
  async getUserLanguageStats(username) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/language/stats/${username}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        if (response.status === 404) {
          throw new Error('User not found');
        } else if (response.status === 400) {
          throw new Error('User scan not completed');
        }
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Error fetching user language stats:', error);
      throw error;
    }
  }

  /**
   * Get global language statistics
   * @param {number} limit - Number of languages to fetch
   * @returns {Promise<Object>} Global language statistics
   */
  async getGlobalLanguageStats(limit = 10) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/language/global-stats?limit=${limit}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Error fetching global language stats:', error);
      throw error;
    }
  }

  /**
   * Get tech stack data for a specific user
   * @param {string} username - GitHub username
   * @returns {Promise<Object>} Tech stack data
   */
  async getUserTechStack(username) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/language/tech-stack/${username}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        if (response.status === 404) {
          throw new Error('User not found');
        } else if (response.status === 400) {
          throw new Error('User scan not completed');
        }
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Error fetching user tech stack:', error);
      throw error;
    }
  }

  /**
   * Get current user from localStorage or session
   * @returns {string|null} Current username
   */
  getCurrentUser() {
    // Priority 1: Check for github_username (set after successful scan)
    const githubUsername = localStorage.getItem('github_username');
    if (githubUsername) {
      return githubUsername;
    }

    // Priority 2: Check for stored user data from authentication
    const storedUser = localStorage.getItem('currentUser');
    if (storedUser) {
      try {
        const userData = JSON.parse(storedUser);
        return userData.username || userData.github_username || userData.login;
      } catch (e) {
        // If it's just a string, return it
        return storedUser;
      }
    }

    // Priority 3: Check sessionStorage
    const sessionUser = sessionStorage.getItem('currentUser');
    if (sessionUser) {
      try {
        const userData = JSON.parse(sessionUser);
        return userData.username || userData.github_username || userData.login;
      } catch (e) {
        return sessionUser;
      }
    }

    // Priority 4: Check for V3 scan data
    const v3ScanData = localStorage.getItem('v3_scan_data');
    if (v3ScanData) {
      try {
        const scanData = JSON.parse(v3ScanData);
        if (scanData.username) {
          return scanData.username;
        }
      } catch (e) {
        console.warn('Failed to parse V3 scan data:', e);
      }
    }

    // Priority 5: Check for GitHub token and fetch user info
    const githubToken = localStorage.getItem('github_token');
    if (githubToken) {
      // We have a token but no username stored, we should fetch it
      this.fetchUserFromToken(githubToken);
      return null; // Return null for now, will be available after fetch
    }

    // Priority 6: Try to get from URL params (for testing)
    const urlParams = new URLSearchParams(window.location.search);
    const urlUser = urlParams.get('user');
    if (urlUser) {
      return urlUser;
    }

    // Priority 7: For development/testing, return a default user
    if (import.meta.env.DEV) {
      return 'Srie06'; // Default test user
    }

    return null;
  }

  /**
   * Fetch user info from GitHub token and store it
   * @param {string} token - GitHub access token
   */
  async fetchUserFromToken(token) {
    try {
      const response = await fetch('https://api.github.com/user', {
        headers: {
          'Authorization': `token ${token}`,
          'Accept': 'application/vnd.github.v3+json'
        }
      });

      if (response.ok) {
        const userData = await response.json();
        localStorage.setItem('github_username', userData.login);
        localStorage.setItem('currentUser', JSON.stringify({
          username: userData.login,
          login: userData.login,
          name: userData.name,
          avatar_url: userData.avatar_url,
          bio: userData.bio,
          company: userData.company,
          location: userData.location,
          blog: userData.blog,
          public_repos: userData.public_repos,
          followers: userData.followers,
          following: userData.following,
          created_at: userData.created_at
        }));
        return userData.login;
      }
    } catch (error) {
      console.error('Failed to fetch user from token:', error);
    }
    return null;
  }

  /**
   * Set current user for testing or manual override
   * @param {string} username - GitHub username to set
   */
  setCurrentUser(username) {
    localStorage.setItem('currentUser', username);
    localStorage.setItem('github_username', username);
  }

  /**
   * Clear current user data (for logout)
   */
  clearCurrentUser() {
    localStorage.removeItem('currentUser');
    localStorage.removeItem('github_username');
    localStorage.removeItem('v3_scan_data');
    localStorage.removeItem('github_token');
    sessionStorage.removeItem('currentUser');
  }

  /**
   * Get mock data for development/fallback
   * @returns {Object} Mock language data
   */
  getMockLanguageData() {
    return {
      username: 'demo_user',
      statistics: {
        total_files: 386,
        total_lines: 31700,
        languages_used: 6,
        tech_stack_count: 18
      },
      languages: [
        { name: 'JavaScript', percentage: 42.5, color: '#F7DF1E', files: 156, lines: 12450 },
        { name: 'Python', percentage: 28.3, color: '#3776AB', files: 89, lines: 8920 },
        { name: 'TypeScript', percentage: 15.7, color: '#3178C6', files: 67, lines: 5680 },
        { name: 'HTML', percentage: 6.8, color: '#E34F26', files: 34, lines: 2340 },
        { name: 'CSS', percentage: 4.2, color: '#1572B6', files: 28, lines: 1890 },
        { name: 'Shell', percentage: 2.5, color: '#89E051', files: 12, lines: 450 },
      ],
      tech_stack: {
        frontend: [
          { name: 'React', color: '#61DAFB' },
          { name: 'Vue.js', color: '#4FC08D' },
          { name: 'Angular', color: '#DD0031' },
        ],
        backend: [
          { name: 'Node.js', color: '#339933' },
          { name: 'Express', color: '#000000' },
          { name: 'MongoDB', color: '#47A248' },
          { name: 'PostgreSQL', color: '#336791' },
          { name: 'Redis', color: '#DC382D' },
          { name: 'Docker', color: '#2496ED' },
        ],
        ml: [
          { name: 'TensorFlow', color: '#FF6F00' },
          { name: 'PyTorch', color: '#EE4C2C' },
          { name: 'Scikit-learn', color: '#F7931E' },
          { name: 'Pandas', color: '#150458' },
        ],
      },
      last_updated: new Date().toISOString()
    };
  }

  /**
   * Get mock global data for development/fallback
   * @returns {Object} Mock global language data
   */
  getMockGlobalData() {
    return {
      global_statistics: {
        total_users: 1250,
        total_files: 485000,
        total_lines: 12500000,
        unique_languages: 25
      },
      languages: [
        { name: 'JavaScript', user_count: 450, avg_score: 78.5, total_files: 125000, total_lines: 3200000, color: '#F7DF1E' },
        { name: 'Python', user_count: 380, avg_score: 82.1, total_files: 98000, total_lines: 2800000, color: '#3776AB' },
        { name: 'TypeScript', user_count: 290, avg_score: 85.3, total_files: 67000, total_lines: 1900000, color: '#3178C6' },
        { name: 'Java', user_count: 220, avg_score: 79.8, total_files: 54000, total_lines: 1600000, color: '#ED8B00' },
        { name: 'C++', user_count: 180, avg_score: 88.2, total_files: 42000, total_lines: 1200000, color: '#00599C' },
      ],
      last_updated: new Date().toISOString()
    };
  }
}

export default new LanguageService();