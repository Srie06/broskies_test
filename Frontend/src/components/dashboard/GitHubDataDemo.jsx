import { useState } from 'react';
import { useGitHubData } from '../../hooks/useGitHubData';

const GitHubDataDemo = () => {
  const [username, setUsername] = useState('octocat');
  const [inputUsername, setInputUsername] = useState('octocat');

  const {
    data,
    loading,
    error,
    refreshData,
    userProfile,
    repositoryAnalysis,
    activityFeed,
    isDataOutdated
  } = useGitHubData(username, {
    autoFetch: true,
    includeActivity: true,
    includeLanguageAnalysis: true
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    if (inputUsername.trim()) {
      setUsername(inputUsername.trim());
    }
  };

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <h2 className="text-2xl font-bold mb-6">GitHub Data Integration Demo</h2>
      
      {/* Username Input */}
      <form onSubmit={handleSubmit} className="mb-6">
        <div className="flex gap-2">
          <input
            type="text"
            value={inputUsername}
            onChange={(e) => setInputUsername(e.target.value)}
            placeholder="Enter GitHub username"
            className="px-3 py-2 border border-gray-300 rounded-md flex-1"
          />
          <button
            type="submit"
            disabled={loading}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
          >
            Load User
          </button>
          <button
            type="button"
            onClick={refreshData}
            disabled={loading}
            className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50"
          >
            Refresh
          </button>
        </div>
      </form>

      {/* Loading State */}
      {loading && (
        <div className="text-center py-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-2 text-gray-600">Loading GitHub data...</p>
        </div>
      )}

      {/* Error State */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-md p-4 mb-6">
          <p className="text-red-800">{error}</p>
        </div>
      )}

      {/* Data Outdated Warning */}
      {isDataOutdated && !loading && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-md p-4 mb-6">
          <p className="text-yellow-800">Data may be outdated. Click refresh to get latest information.</p>
        </div>
      )}

      {/* User Profile */}
      {userProfile && (
        <div className="bg-white border border-gray-200 rounded-lg p-6 mb-6">
          <h3 className="text-lg font-semibold mb-4">User Profile</h3>
          <div className="flex items-start gap-4">
            {userProfile.avatarUrl && (
              <img
                src={userProfile.avatarUrl}
                alt={userProfile.name || userProfile.githubUsername}
                className="w-16 h-16 rounded-full"
              />
            )}
            <div>
              <h4 className="font-semibold">{userProfile.name || userProfile.githubUsername}</h4>
              <p className="text-gray-600">@{userProfile.githubUsername}</p>
              {userProfile.bio && <p className="mt-2">{userProfile.bio}</p>}
              <div className="mt-2 text-sm text-gray-500">
                <span>{userProfile.publicRepos} repos</span>
                <span className="mx-2">•</span>
                <span>{userProfile.followers} followers</span>
                <span className="mx-2">•</span>
                <span>{userProfile.following} following</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Repository Analysis */}
      {repositoryAnalysis && (
        <div className="bg-white border border-gray-200 rounded-lg p-6 mb-6">
          <h3 className="text-lg font-semibold mb-4">Repository Analysis</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-2xl font-bold text-blue-600">{repositoryAnalysis.totalRepos}</p>
              <p className="text-sm text-gray-600">Total Repos</p>
            </div>
            <div>
              <p className="text-2xl font-bold text-green-600">{repositoryAnalysis.totalStars}</p>
              <p className="text-sm text-gray-600">Total Stars</p>
            </div>
            <div>
              <p className="text-2xl font-bold text-purple-600">{repositoryAnalysis.totalForks}</p>
              <p className="text-sm text-gray-600">Total Forks</p>
            </div>
            <div>
              <p className="text-lg font-bold text-orange-600">{repositoryAnalysis.primaryLanguage || 'N/A'}</p>
              <p className="text-sm text-gray-600">Primary Language</p>
            </div>
          </div>
        </div>
      )}

      {/* Activity Feed */}
      {activityFeed && activityFeed.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-lg p-6 mb-6">
          <h3 className="text-lg font-semibold mb-4">Recent Activity</h3>
          <div className="space-y-3">
            {activityFeed.slice(0, 5).map((activity) => (
              <div key={activity.id} className="flex items-start gap-3 p-3 bg-gray-50 rounded-md">
                <div className="w-2 h-2 bg-blue-500 rounded-full mt-2"></div>
                <div>
                  <p className="text-sm font-medium">{activity.description}</p>
                  <p className="text-xs text-gray-500">{activity.repo}</p>
                  <p className="text-xs text-gray-400">{new Date(activity.date).toLocaleDateString()}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Raw Data (for debugging) */}
      {data && (
        <details className="bg-gray-50 border border-gray-200 rounded-lg p-4">
          <summary className="cursor-pointer font-semibold">Raw Data (Debug)</summary>
          <pre className="mt-4 text-xs overflow-auto">
            {JSON.stringify(data, null, 2)}
          </pre>
        </details>
      )}
    </div>
  );
};

export default GitHubDataDemo;