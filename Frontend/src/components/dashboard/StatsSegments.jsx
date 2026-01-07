const StatsSegments = ({ 
  publicRepos = 0,
  primaryLanguage = 'JavaScript',
  followers = 0,
  lastScan = null
}) => {
  const formatLastScan = (dateString) => {
    if (!dateString) return 'Never';
    
    const date = new Date(dateString);
    const now = new Date();
    const diffInHours = Math.floor((now - date) / (1000 * 60 * 60));
    
    if (diffInHours < 1) return 'Just now';
    if (diffInHours < 24) return `${diffInHours}h ago`;
    
    const diffInDays = Math.floor(diffInHours / 24);
    if (diffInDays < 7) return `${diffInDays}d ago`;
    
    const diffInWeeks = Math.floor(diffInDays / 7);
    if (diffInWeeks < 4) return `${diffInWeeks}w ago`;
    
    const diffInMonths = Math.floor(diffInDays / 30);
    if (diffInMonths < 12) return `${diffInMonths}mo ago`;
    
    return date.toLocaleDateString('en-US', { 
      year: 'numeric', 
      month: 'short' 
    });
  };

  const formatNumber = (num) => {
    if (num >= 1000000) {
      return (num / 1000000).toFixed(1) + 'M';
    }
    if (num >= 1000) {
      return (num / 1000).toFixed(1) + 'K';
    }
    return num.toString();
  };

  const getLanguageColor = (language) => {
    const colors = {
      'JavaScript': 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-400',
      'TypeScript': 'bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-400',
      'Python': 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400',
      'Java': 'bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-400',
      'C++': 'bg-purple-100 text-purple-800 dark:bg-purple-900/30 dark:text-purple-400',
      'C#': 'bg-indigo-100 text-indigo-800 dark:bg-indigo-900/30 dark:text-indigo-400',
      'Go': 'bg-cyan-100 text-cyan-800 dark:bg-cyan-900/30 dark:text-cyan-400',
      'Rust': 'bg-orange-100 text-orange-800 dark:bg-orange-900/30 dark:text-orange-400',
      'PHP': 'bg-violet-100 text-violet-800 dark:bg-violet-900/30 dark:text-violet-400',
      'Ruby': 'bg-pink-100 text-pink-800 dark:bg-pink-900/30 dark:text-pink-400',
      'Swift': 'bg-orange-100 text-orange-800 dark:bg-orange-900/30 dark:text-orange-400',
      'Kotlin': 'bg-purple-100 text-purple-800 dark:bg-purple-900/30 dark:text-purple-400',
    };
    return colors[language] || 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300';
  };

  const getScanStatusColor = (dateString) => {
    if (!dateString) return 'text-gray-500 dark:text-gray-400';
    
    const date = new Date(dateString);
    const now = new Date();
    const diffInDays = Math.floor((now - date) / (1000 * 60 * 60 * 24));
    
    if (diffInDays <= 1) return 'text-green-600 dark:text-green-400';
    if (diffInDays <= 7) return 'text-yellow-600 dark:text-yellow-400';
    return 'text-red-600 dark:text-red-400';
  };

  const segments = [
    {
      id: 'repos',
      label: 'Public Repos',
      value: formatNumber(publicRepos),
      icon: (
        <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
        </svg>
      ),
      color: 'text-blue-600 dark:text-blue-400',
      bgColor: 'bg-blue-50 dark:bg-blue-900/20'
    },
    {
      id: 'language',
      label: 'Primary Language',
      value: primaryLanguage,
      icon: (
        <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
        </svg>
      ),
      color: 'text-purple-600 dark:text-purple-400',
      bgColor: 'bg-purple-50 dark:bg-purple-900/20',
      badge: true,
      badgeColor: getLanguageColor(primaryLanguage)
    },
    {
      id: 'followers',
      label: 'Followers',
      value: formatNumber(followers),
      icon: (
        <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
        </svg>
      ),
      color: 'text-green-600 dark:text-green-400',
      bgColor: 'bg-green-50 dark:bg-green-900/20'
    },
    {
      id: 'lastScan',
      label: 'Last Scan',
      value: formatLastScan(lastScan),
      icon: (
        <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
      color: getScanStatusColor(lastScan),
      bgColor: lastScan ? 'bg-gray-50 dark:bg-gray-800/50' : 'bg-red-50 dark:bg-red-900/20'
    }
  ];

  return (
    <div className="grid grid-cols-2 gap-2 h-full">
      {segments.map((segment) => (
        <div 
          key={segment.id}
          className={`${segment.bgColor} rounded-lg p-2 flex flex-col justify-between transition-all duration-200 hover:shadow-sm border border-gray-100 dark:border-gray-700 min-h-0`}
        >
          {/* Header */}
          <div className="flex items-center justify-between mb-1">
            <div className={`${segment.color} flex-shrink-0`}>
              {segment.icon}
            </div>
            {segment.badge && (
              <span className={`px-1 py-0.5 rounded font-medium ${segment.badgeColor} flex-shrink-0 text-xs`}>
                {segment.value}
              </span>
            )}
          </div>
          
          {/* Content */}
          <div className="flex-1 min-h-0">
            <div className="text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wide mb-0.5 leading-tight">
              {segment.label}
            </div>
            {!segment.badge && (
              <div className={`text-sm font-bold ${segment.color} leading-tight`}>
                {segment.value}
              </div>
            )}
          </div>
        </div>
      ))}
    </div>
  );
};

export default StatsSegments;