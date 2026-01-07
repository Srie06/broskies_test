import { useMemo } from 'react';

// Activity type icons mapping
const ActivityIcons = {
  PushEvent: (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-8.707l-3-3a1 1 0 00-1.414 0l-3 3a1 1 0 001.414 1.414L9 9.414V13a1 1 0 102 0V9.414l1.293 1.293a1 1 0 001.414-1.414z" clipRule="evenodd" />
    </svg>
  ),
  PullRequestEvent: (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
      <path fillRule="evenodd" d="M6 2a2 2 0 00-2 2v12a2 2 0 002 2h8a2 2 0 002-2V4a2 2 0 00-2-2H6zm1 2a1 1 0 000 2h6a1 1 0 100-2H7zm6 7a1 1 0 011 1v3a1 1 0 11-2 0v-3a1 1 0 011-1zm-3 3a1 1 0 100 2h.01a1 1 0 100-2H10zm-4 1a1 1 0 011-1h.01a1 1 0 110 2H7a1 1 0 01-1-1z" clipRule="evenodd" />
    </svg>
  ),
  IssuesEvent: (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
      <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
    </svg>
  ),
  WatchEvent: (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
      <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
    </svg>
  ),
  ForkEvent: (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
      <path fillRule="evenodd" d="M7.707 3.293a1 1 0 010 1.414L5.414 7H11a7 7 0 017 7v2a1 1 0 11-2 0v-2a5 5 0 00-5-5H5.414l2.293 2.293a1 1 0 11-1.414 1.414l-4-4a1 1 0 010-1.414l4-4a1 1 0 011.414 0z" clipRule="evenodd" />
    </svg>
  ),
  CreateEvent: (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
      <path fillRule="evenodd" d="M10 3a1 1 0 011 1v5h5a1 1 0 110 2h-5v5a1 1 0 11-2 0v-5H4a1 1 0 110-2h5V4a1 1 0 011-1z" clipRule="evenodd" />
    </svg>
  ),
  ReleaseEvent: (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
      <path fillRule="evenodd" d="M3 17a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm3.293-7.707a1 1 0 011.414 0L9 10.586V3a1 1 0 112 0v7.586l1.293-1.293a1 1 0 111.414 1.414l-3 3a1 1 0 01-1.414 0l-3-3a1 1 0 010-1.414z" clipRule="evenodd" />
    </svg>
  ),
  // Legacy support for old format
  commit: (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-8.707l-3-3a1 1 0 00-1.414 0l-3 3a1 1 0 001.414 1.414L9 9.414V13a1 1 0 102 0V9.414l1.293 1.293a1 1 0 001.414-1.414z" clipRule="evenodd" />
    </svg>
  ),
  pr: (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
      <path fillRule="evenodd" d="M6 2a2 2 0 00-2 2v12a2 2 0 002 2h8a2 2 0 002-2V4a2 2 0 00-2-2H6zm1 2a1 1 0 000 2h6a1 1 0 100-2H7zm6 7a1 1 0 011 1v3a1 1 0 11-2 0v-3a1 1 0 011-1zm-3 3a1 1 0 100 2h.01a1 1 0 100-2H10zm-4 1a1 1 0 011-1h.01a1 1 0 110 2H7a1 1 0 01-1-1z" clipRule="evenodd" />
    </svg>
  ),
  issue: (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
      <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
    </svg>
  ),
  star: (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
      <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
    </svg>
  ),
  fork: (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
      <path fillRule="evenodd" d="M7.707 3.293a1 1 0 010 1.414L5.414 7H11a7 7 0 017 7v2a1 1 0 11-2 0v-2a5 5 0 00-5-5H5.414l2.293 2.293a1 1 0 11-1.414 1.414l-4-4a1 1 0 010-1.414l4-4a1 1 0 011.414 0z" clipRule="evenodd" />
    </svg>
  ),
  release: (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
      <path fillRule="evenodd" d="M3 17a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm3.293-7.707a1 1 0 011.414 0L9 10.586V3a1 1 0 112 0v7.586l1.293-1.293a1 1 0 111.414 1.414l-3 3a1 1 0 01-1.414 0l-3-3a1 1 0 010-1.414z" clipRule="evenodd" />
    </svg>
  )
};

// Activity type colors with dark theme support
const ActivityColors = {
  PushEvent: 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/30',
  PullRequestEvent: 'text-blue-600 bg-blue-100 dark:text-blue-400 dark:bg-blue-900/30',
  IssuesEvent: 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/30',
  WatchEvent: 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/30',
  ForkEvent: 'text-purple-600 bg-purple-100 dark:text-purple-400 dark:bg-purple-900/30',
  CreateEvent: 'text-indigo-600 bg-indigo-100 dark:text-indigo-400 dark:bg-indigo-900/30',
  ReleaseEvent: 'text-pink-600 bg-pink-100 dark:text-pink-400 dark:bg-pink-900/30',
  // Legacy support
  commit: 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/30',
  pr: 'text-blue-600 bg-blue-100 dark:text-blue-400 dark:bg-blue-900/30',
  issue: 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/30',
  star: 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/30',
  fork: 'text-purple-600 bg-purple-100 dark:text-purple-400 dark:bg-purple-900/30',
  release: 'text-indigo-600 bg-indigo-100 dark:text-indigo-400 dark:bg-indigo-900/30'
};

// Format relative time
const formatRelativeTime = (dateString) => {
  const date = new Date(dateString);
  const now = new Date();
  const diffInSeconds = Math.floor((now - date) / 1000);
  
  if (diffInSeconds < 60) {
    return 'just now';
  } else if (diffInSeconds < 3600) {
    const minutes = Math.floor(diffInSeconds / 60);
    return `${minutes}m ago`;
  } else if (diffInSeconds < 86400) {
    const hours = Math.floor(diffInSeconds / 3600);
    return `${hours}h ago`;
  } else if (diffInSeconds < 604800) {
    const days = Math.floor(diffInSeconds / 86400);
    return `${days}d ago`;
  } else {
    return date.toLocaleDateString();
  }
};

// Format activity description based on type
const formatActivityDescription = (activity) => {
  // Handle both new GitHub API format and legacy format
  if (activity.description && typeof activity.description === 'string') {
    return activity.description;
  }

  const { type, repo, metadata = {} } = activity;
  
  switch (type) {
    case 'PushEvent':
    case 'commit': {
      const commitCount = metadata.commits || metadata.commitCount || 1;
      return commitCount === 1 
        ? `Pushed 1 commit to ${repo}`
        : `Pushed ${commitCount} commits to ${repo}`;
    }
    
    case 'PullRequestEvent':
    case 'pr': {
      const action = metadata.action || 'opened';
      return `${action.charAt(0).toUpperCase() + action.slice(1)} pull request in ${repo}`;
    }
    
    case 'IssuesEvent':
    case 'issue': {
      const issueAction = metadata.action || 'opened';
      return `${issueAction.charAt(0).toUpperCase() + issueAction.slice(1)} issue in ${repo}`;
    }
    
    case 'WatchEvent':
    case 'star':
      return `Starred ${repo}`;
    
    case 'ForkEvent':
    case 'fork':
      return `Forked ${repo}`;
    
    case 'CreateEvent': {
      const refType = metadata.refType || 'repository';
      const ref = metadata.ref;
      if (refType === 'repository') {
        return `Created repository ${repo}`;
      } else if (refType === 'branch') {
        return `Created branch ${ref} in ${repo}`;
      } else if (refType === 'tag') {
        return `Created tag ${ref} in ${repo}`;
      }
      return `Created ${refType} in ${repo}`;
    }
    
    case 'ReleaseEvent':
    case 'release': {
      const version = metadata.version || 'new version';
      return `Released ${version} in ${repo}`;
    }
    
    default:
      return `Activity in ${repo}`;
  }
};

// Mock activities data (moved outside component to avoid Date.now() in render)
const getMockActivities = () => [
  {
    id: '1',
    type: 'commit',
    repo: 'user/awesome-project',
    repoUrl: 'https://github.com/user/awesome-project',
    date: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(), // 2 hours ago
    description: 'Fixed authentication bug',
    metadata: { commitCount: 3 }
  },
  {
    id: '2',
    type: 'pr',
    repo: 'opensource/react-library',
    repoUrl: 'https://github.com/opensource/react-library',
    date: new Date(Date.now() - 6 * 60 * 60 * 1000).toISOString(), // 6 hours ago
    description: 'Add new component features',
    metadata: { action: 'opened' }
  },
  {
    id: '3',
    type: 'star',
    repo: 'awesome/developer-tools',
    repoUrl: 'https://github.com/awesome/developer-tools',
    date: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(), // 1 day ago
    description: 'Starred repository',
    metadata: {}
  },
  {
    id: '4',
    type: 'issue',
    repo: 'user/personal-website',
    repoUrl: 'https://github.com/user/personal-website',
    date: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(), // 2 days ago
    description: 'Mobile responsiveness improvements needed',
    metadata: { action: 'opened' }
  },
  {
    id: '5',
    type: 'release',
    repo: 'user/npm-package',
    repoUrl: 'https://github.com/user/npm-package',
    date: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000).toISOString(), // 3 days ago
    description: 'Released new version',
    metadata: { version: 'v2.1.0' }
  },
  {
    id: '6',
    type: 'fork',
    repo: 'trending/ai-library',
    repoUrl: 'https://github.com/trending/ai-library',
    date: new Date(Date.now() - 4 * 24 * 60 * 60 * 1000).toISOString(), // 4 days ago
    description: 'Forked repository',
    metadata: {}
  }
];

const ActivityFeed = ({ activities = [], className = '' }) => {
  // Memoize sorted activities to avoid unnecessary re-renders
  const displayActivities = useMemo(() => {
    return [...activities]
      .sort((a, b) => new Date(b.date) - new Date(a.date))
      .slice(0, 8); // Reduced to 8 for better fitting
  }, [activities]);

  // Default mock data if no activities provided
  const mockActivities = getMockActivities();

  const activitiesToShow = displayActivities.length > 0 ? displayActivities : mockActivities;

  if (activitiesToShow.length === 0) {
    return (
      <div className={`flex items-center justify-center h-full ${className}`}>
        <div className="text-center">
          <div className="text-gray-400 dark:text-gray-500 text-sm mb-2">No Recent Activity</div>
          <div className="text-gray-500 dark:text-gray-600 text-xs">Your GitHub activity will appear here</div>
        </div>
      </div>
    );
  }

  return (
    <div className={`h-full ${className}`}>
      <div className="h-full overflow-y-auto scrollbar-thin scrollbar-thumb-gray-300 dark:scrollbar-thumb-gray-600 scrollbar-track-gray-100 dark:scrollbar-track-gray-800">
        <div className="space-y-2 pr-2">
          {activitiesToShow.map((activity) => {
            const icon = ActivityIcons[activity.type] || ActivityIcons.commit;
            const colorClass = ActivityColors[activity.type] || ActivityColors.commit;
            const formattedDescription = formatActivityDescription(activity);
            const relativeTime = formatRelativeTime(activity.date);

            return (
              <div key={activity.id} className="flex items-start space-x-3 group">
                {/* Activity Icon */}
                <div className={`flex-shrink-0 w-7 h-7 rounded-full flex items-center justify-center ${colorClass} group-hover:scale-110 transition-transform duration-200`}>
                  {icon}
                </div>

                {/* Activity Content */}
                <div className="flex-1 min-w-0">
                  <div className="text-xs text-gray-900 dark:text-gray-100 font-medium leading-tight line-clamp-2">
                    {formattedDescription}
                  </div>
                  
                  {/* Repository Link */}
                  {activity.repoUrl && (
                    <div className="mt-1">
                      <a 
                        href={activity.repoUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-xs text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300 hover:underline transition-colors duration-200 truncate block"
                      >
                        {activity.repo}
                      </a>
                    </div>
                  )}
                  
                  {/* Timestamp */}
                  <div className="mt-1 text-xs text-gray-500 dark:text-gray-400">
                    {relativeTime}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default ActivityFeed;