import { useState } from 'react';
import { Trophy, Medal, Award, Clock, Users, GraduationCap, MapPin, Globe } from 'lucide-react';

const Leaderboard = ({ 
  regionalRankings = [],
  universityRankings = [],
  globalRankings = [],
  currentUser = 'developer123',
  lastUpdated = new Date().toISOString(),
  className = "" 
}) => {
  const [activeTab, setActiveTab] = useState('regional');

  const formatTimeAgo = (dateString) => {
    const now = new Date();
    const date = new Date(dateString);
    const diffInMinutes = Math.floor((now - date) / (1000 * 60));
    
    if (diffInMinutes < 1) return 'Just now';
    if (diffInMinutes < 60) return `${diffInMinutes}m ago`;
    if (diffInMinutes < 1440) return `${Math.floor(diffInMinutes / 60)}h ago`;
    return `${Math.floor(diffInMinutes / 1440)}d ago`;
  };

  const getRankIcon = (rank) => {
    if (rank === 1) return <Trophy className="w-4 h-4 text-yellow-500" />;
    if (rank === 2) return <Medal className="w-4 h-4 text-gray-400" />;
    if (rank === 3) return <Award className="w-4 h-4 text-amber-600" />;
    return <span className="w-4 h-4 flex items-center justify-center text-xs font-bold text-gray-500">#{rank}</span>;
  };

  const getScoreColor = (score) => {
    if (score >= 90) return 'text-green-600 dark:text-green-400';
    if (score >= 75) return 'text-blue-600 dark:text-blue-400';
    if (score >= 60) return 'text-yellow-600 dark:text-yellow-400';
    return 'text-red-600 dark:text-red-400';
  };

  const LeaderboardList = ({ rankings, type }) => {
    if (!rankings || rankings.length === 0) {
      return (
        <div className="flex flex-col items-center justify-center py-8 text-center">
          <div className="w-12 h-12 bg-gray-100 dark:bg-gray-700 rounded-full flex items-center justify-center mb-3">
            {type === 'regional' ? (
              <MapPin className="w-6 h-6 text-gray-400" />
            ) : type === 'university' ? (
              <GraduationCap className="w-6 h-6 text-gray-400" />
            ) : (
              <Globe className="w-6 h-6 text-gray-400" />
            )}
          </div>
          <h3 className="text-sm font-medium text-gray-900 dark:text-white mb-1">
            No {type} rankings yet
          </h3>
          <p className="text-xs text-gray-500 dark:text-gray-400 max-w-xs">
            Complete your profile setup to participate in {type} rankings and see how you compare with other developers.
          </p>
        </div>
      );
    }

    return (
      <div className="space-y-2">
        {rankings.map((entry, index) => (
          <div
            key={entry.username || index}
            className={`flex items-center justify-between p-2 rounded-lg transition-colors duration-200 ${
              entry.isCurrentUser || entry.username === currentUser
                ? 'bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800'
                : 'bg-gray-50 dark:bg-gray-700/50 hover:bg-gray-100 dark:hover:bg-gray-700'
            }`}
          >
            <div className="flex items-center space-x-3">
              {getRankIcon(entry.rank)}
              <div className="flex flex-col">
                <span className={`text-sm font-medium ${
                  entry.isCurrentUser || entry.username === currentUser
                    ? 'text-blue-900 dark:text-blue-100'
                    : 'text-gray-900 dark:text-white'
                }`}>
                  {entry.username}
                  {(entry.isCurrentUser || entry.username === currentUser) && (
                    <span className="ml-2 text-xs text-blue-600 dark:text-blue-400">(You)</span>
                  )}
                </span>
                {entry.location && (
                  <span className="text-xs text-gray-500 dark:text-gray-400">
                    {entry.location}
                  </span>
                )}
              </div>
            </div>
            <div className="text-right">
              <div className={`text-sm font-semibold ${getScoreColor(entry.score)}`}>
                {entry.score}
              </div>
              <div className="text-xs text-gray-500 dark:text-gray-400">
                pts
              </div>
            </div>
          </div>
        ))}
      </div>
    );
  };

  return (
    <div className={`flex flex-col ${className}`}>
      {/* Header with Tabs */}
      <div className="mb-4">
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white">Leaderboards</h3>
          <div className="flex items-center space-x-1 text-xs text-gray-500 dark:text-gray-400">
            <Clock className="w-3 h-3" />
            <span>{formatTimeAgo(lastUpdated)}</span>
          </div>
        </div>
        
        {/* Tab Navigation */}
        <div className="flex space-x-1 bg-gray-100 dark:bg-gray-700 rounded-lg p-1">
          <button
            onClick={() => setActiveTab('regional')}
            className={`flex-1 flex items-center justify-center space-x-2 px-3 py-2 text-xs font-medium rounded-md transition-colors duration-200 ${
              activeTab === 'regional'
                ? 'bg-white dark:bg-gray-600 text-gray-900 dark:text-white shadow-sm'
                : 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white'
            }`}
          >
            <MapPin className="w-3 h-3" />
            <span>Regional</span>
            <span className="bg-gray-200 dark:bg-gray-500 text-gray-700 dark:text-gray-300 px-1.5 py-0.5 rounded-full text-xs">
              {regionalRankings.length}
            </span>
          </button>
          
          <button
            onClick={() => setActiveTab('university')}
            className={`flex-1 flex items-center justify-center space-x-2 px-3 py-2 text-xs font-medium rounded-md transition-colors duration-200 ${
              activeTab === 'university'
                ? 'bg-white dark:bg-gray-600 text-gray-900 dark:text-white shadow-sm'
                : 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white'
            }`}
          >
            <GraduationCap className="w-3 h-3" />
            <span>University</span>
            <span className="bg-gray-200 dark:bg-gray-500 text-gray-700 dark:text-gray-300 px-1.5 py-0.5 rounded-full text-xs">
              {universityRankings.length}
            </span>
          </button>

          <button
            onClick={() => setActiveTab('global')}
            className={`flex-1 flex items-center justify-center space-x-2 px-3 py-2 text-xs font-medium rounded-md transition-colors duration-200 ${
              activeTab === 'global'
                ? 'bg-white dark:bg-gray-600 text-gray-900 dark:text-white shadow-sm'
                : 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white'
            }`}
          >
            <Globe className="w-3 h-3" />
            <span>Global</span>
            <span className="bg-gray-200 dark:bg-gray-500 text-gray-700 dark:text-gray-300 px-1.5 py-0.5 rounded-full text-xs">
              {globalRankings.length}
            </span>
          </button>
        </div>
      </div>

      {/* Leaderboard Content */}
      <div className="flex-1">
        {activeTab === 'regional' && (
          <LeaderboardList rankings={regionalRankings} type="regional" />
        )}
        {activeTab === 'university' && (
          <LeaderboardList rankings={universityRankings} type="university" />
        )}
        {activeTab === 'global' && (
          <LeaderboardList rankings={globalRankings} type="global" />
        )}
      </div>

      {/* Footer Stats */}
      {(regionalRankings.length > 0 || universityRankings.length > 0 || globalRankings.length > 0) && (
        <div className="mt-4 pt-3 border-t border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-center space-x-4 text-xs text-gray-500 dark:text-gray-400">
            <div className="flex items-center space-x-1">
              <Users className="w-3 h-3" />
              <span>
                {activeTab === 'regional' ? regionalRankings.length : 
                 activeTab === 'university' ? universityRankings.length : 
                 globalRankings.length} developers
              </span>
            </div>
            <div className="w-1 h-1 bg-gray-300 dark:bg-gray-600 rounded-full"></div>
            <div>Updated {formatTimeAgo(lastUpdated)}</div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Leaderboard;