/**
 * Data processing utilities for GitHub data analysis
 */

/**
 * Process repository data to extract meaningful insights
 * @param {Array} repositories - Array of repository objects from GitHub API
 * @returns {Object} Processed repository analysis
 */
export const processRepositoryData = (repositories) => {
  if (!repositories || !Array.isArray(repositories)) {
    return {
      totalRepos: 0,
      publicRepos: 0,
      languages: {},
      primaryLanguage: null,
      totalStars: 0,
      totalForks: 0,
      recentActivity: null,
      topRepositories: []
    };
  }

  const analysis = {
    totalRepos: repositories.length,
    publicRepos: repositories.filter(repo => !repo.private).length,
    languages: {},
    primaryLanguage: null,
    totalStars: 0,
    totalForks: 0,
    recentActivity: null,
    topRepositories: []
  };

  // Process each repository
  repositories.forEach(repo => {
    // Accumulate stars and forks
    analysis.totalStars += repo.stargazers_count || 0;
    analysis.totalForks += repo.forks_count || 0;

    // Track languages (if available in repo data)
    if (repo.language) {
      analysis.languages[repo.language] = (analysis.languages[repo.language] || 0) + 1;
    }

    // Track most recent activity
    if (repo.updated_at) {
      const updatedDate = new Date(repo.updated_at);
      if (!analysis.recentActivity || updatedDate > new Date(analysis.recentActivity)) {
        analysis.recentActivity = repo.updated_at;
      }
    }
  });

  // Determine primary language (most used)
  if (Object.keys(analysis.languages).length > 0) {
    analysis.primaryLanguage = Object.entries(analysis.languages)
      .sort(([,a], [,b]) => b - a)[0][0];
  }

  // Get top repositories by stars
  analysis.topRepositories = repositories
    .sort((a, b) => (b.stargazers_count || 0) - (a.stargazers_count || 0))
    .slice(0, 10)
    .map(repo => ({
      name: repo.name,
      fullName: repo.full_name,
      description: repo.description,
      language: repo.language,
      stars: repo.stargazers_count || 0,
      forks: repo.forks_count || 0,
      updatedAt: repo.updated_at,
      htmlUrl: repo.html_url
    }));

  return analysis;
};

/**
 * Analyze language distribution from detailed language data
 * @param {Object} languageData - Language data with byte counts
 * @returns {Object} Language analysis with percentages
 */
export const analyzeLanguageDistribution = (languageData) => {
  if (!languageData || typeof languageData !== 'object') {
    return {
      languages: [],
      primaryLanguage: null,
      totalBytes: 0
    };
  }

  const totalBytes = Object.values(languageData).reduce((sum, bytes) => sum + bytes, 0);
  
  if (totalBytes === 0) {
    return {
      languages: [],
      primaryLanguage: null,
      totalBytes: 0
    };
  }

  const languages = Object.entries(languageData)
    .map(([name, bytes]) => ({
      name,
      bytes,
      percentage: (bytes / totalBytes) * 100
    }))
    .sort((a, b) => b.bytes - a.bytes);

  return {
    languages,
    primaryLanguage: languages[0]?.name || null,
    totalBytes
  };
};

/**
 * Process GitHub activity events into a readable format
 * @param {Array} events - Array of GitHub event objects
 * @returns {Array} Processed activity items
 */
export const processActivityFeed = (events) => {
  if (!events || !Array.isArray(events)) {
    return [];
  }

  return events
    .filter(event => event && event.type && event.created_at)
    .map(event => {
      const activity = {
        id: event.id,
        type: event.type,
        date: event.created_at,
        repo: event.repo?.name || 'Unknown',
        repoUrl: event.repo?.url ? `https://github.com/${event.repo.name}` : null,
        description: generateActivityDescription(event),
        metadata: {}
      };

      // Add type-specific metadata
      switch (event.type) {
        case 'PushEvent':
          activity.metadata = {
            commits: event.payload?.commits?.length || 0,
            branch: event.payload?.ref?.replace('refs/heads/', '') || 'main'
          };
          break;
        case 'PullRequestEvent':
          activity.metadata = {
            action: event.payload?.action,
            number: event.payload?.pull_request?.number,
            title: event.payload?.pull_request?.title
          };
          break;
        case 'IssuesEvent':
          activity.metadata = {
            action: event.payload?.action,
            number: event.payload?.issue?.number,
            title: event.payload?.issue?.title
          };
          break;
        case 'WatchEvent':
          activity.metadata = {
            action: event.payload?.action || 'starred'
          };
          break;
        case 'ForkEvent':
          activity.metadata = {
            forkUrl: event.payload?.forkee?.html_url
          };
          break;
        case 'CreateEvent':
          activity.metadata = {
            refType: event.payload?.ref_type,
            ref: event.payload?.ref
          };
          break;
      }

      return activity;
    })
    .slice(0, 20); // Limit to most recent 20 activities
};

/**
 * Generate human-readable description for GitHub events
 * @param {Object} event - GitHub event object
 * @returns {string} Human-readable description
 */
const generateActivityDescription = (event) => {
  switch (event.type) {
    case 'PushEvent': {
      const commitCount = event.payload?.commits?.length || 0;
      const branch = event.payload?.ref?.replace('refs/heads/', '') || 'main';
      return `Pushed ${commitCount} commit${commitCount !== 1 ? 's' : ''} to ${branch}`;
    }
    
    case 'PullRequestEvent': {
      const prAction = event.payload?.action;
      const prNumber = event.payload?.pull_request?.number;
      return `${prAction} pull request #${prNumber}`;
    }
    
    case 'IssuesEvent': {
      const issueAction = event.payload?.action;
      const issueNumber = event.payload?.issue?.number;
      return `${issueAction} issue #${issueNumber}`;
    }
    
    case 'WatchEvent':
      return 'Starred repository';
    
    case 'ForkEvent':
      return 'Forked repository';
    
    case 'CreateEvent': {
      const refType = event.payload?.ref_type;
      const ref = event.payload?.ref;
      if (refType === 'repository') {
        return 'Created repository';
      } else if (refType === 'branch') {
        return `Created branch ${ref}`;
      } else if (refType === 'tag') {
        return `Created tag ${ref}`;
      }
      return `Created ${refType}`;
    }
    
    case 'DeleteEvent': {
      const deleteRefType = event.payload?.ref_type;
      const deleteRef = event.payload?.ref;
      return `Deleted ${deleteRefType} ${deleteRef}`;
    }
    
    case 'ReleaseEvent': {
      const releaseAction = event.payload?.action;
      const releaseName = event.payload?.release?.name || event.payload?.release?.tag_name;
      return `${releaseAction} release ${releaseName}`;
    }
    
    default:
      return event.type.replace('Event', '').toLowerCase();
  }
};

/**
 * Calculate relative time from a date string
 * @param {string} dateString - ISO date string
 * @returns {string} Relative time description
 */
export const getRelativeTime = (dateString) => {
  if (!dateString) return 'Unknown';
  
  const date = new Date(dateString);
  const now = new Date();
  const diffMs = now - date;
  const diffSeconds = Math.floor(diffMs / 1000);
  const diffMinutes = Math.floor(diffSeconds / 60);
  const diffHours = Math.floor(diffMinutes / 60);
  const diffDays = Math.floor(diffHours / 24);
  const diffWeeks = Math.floor(diffDays / 7);
  const diffMonths = Math.floor(diffDays / 30);
  const diffYears = Math.floor(diffDays / 365);

  if (diffSeconds < 60) return 'Just now';
  if (diffMinutes < 60) return `${diffMinutes}m ago`;
  if (diffHours < 24) return `${diffHours}h ago`;
  if (diffDays < 7) return `${diffDays}d ago`;
  if (diffWeeks < 4) return `${diffWeeks}w ago`;
  if (diffMonths < 12) return `${diffMonths}mo ago`;
  return `${diffYears}y ago`;
};

/**
 * Format numbers with appropriate suffixes (K, M, B)
 * @param {number} num - Number to format
 * @returns {string} Formatted number string
 */
export const formatNumber = (num) => {
  if (!num || num === 0) return '0';
  
  if (num >= 1000000000) {
    return (num / 1000000000).toFixed(1) + 'B';
  }
  if (num >= 1000000) {
    return (num / 1000000).toFixed(1) + 'M';
  }
  if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'K';
  }
  return num.toString();
};

/**
 * Validate GitHub username format
 * @param {string} username - Username to validate
 * @returns {boolean} Whether username is valid format
 */
export const isValidGitHubUsername = (username) => {
  if (!username || typeof username !== 'string') return false;
  
  // GitHub username rules:
  // - May only contain alphanumeric characters or single hyphens
  // - Cannot begin or end with a hyphen
  // - Maximum 39 characters
  const githubUsernameRegex = /^[a-zA-Z0-9]([a-zA-Z0-9-]{0,37}[a-zA-Z0-9])?$/;
  return githubUsernameRegex.test(username);
};

export default {
  processRepositoryData,
  analyzeLanguageDistribution,
  processActivityFeed,
  getRelativeTime,
  formatNumber,
  isValidGitHubUsername
};