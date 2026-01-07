import { useState, useEffect } from "react";
import { useLocation } from "react-router-dom";
import { useUser } from "../../contexts/UserContext";
import { ChevronDown, ChevronUp, GitBranch, Bug, Shield, Code } from "lucide-react";

const RepositoryInsights = () => {
  const { user } = useUser();
  const location = useLocation();
  const [repositories, setRepositories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [stats, setStats] = useState(null);
  const [expandedRepo, setExpandedRepo] = useState(null);
  const [filters, setFilters] = useState({
    sortBy: "overall_score",
    sortOrder: "desc",
    languageFilter: "",
    minScore: ""
  });
  const [pagination, setPagination] = useState({
    limit: 20,
    offset: 0,
    total: 0,
    hasMore: false
  });

  // Check if this is an external user
  const scanData = location.state?.scanData;
  const isExternalUser = scanData?.scan_type === "external";

  // If external user, show access denied message
  if (isExternalUser) {
    return (
      <div className="p-8">
        <div className="text-center py-12">
          <div className="text-6xl mb-4">🔒</div>
          <h3 className="text-xl font-semibold text-n-1 mb-2">Access Restricted</h3>
          <p className="text-n-3 mb-4">
            Repository insights are only available for authenticated users scanning their own repositories.
          </p>
          <p className="text-n-4 text-sm">
            External user scans do not store individual repository data for privacy reasons.
          </p>
        </div>
      </div>
    );
  }

  useEffect(() => {
    if (user?.username) {
      fetchRepositories();
      fetchStats();
    }
  }, [user, filters, pagination.offset]);

  const fetchRepositories = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams({
        limit: pagination.limit.toString(),
        offset: pagination.offset.toString(),
        sort_by: filters.sortBy,
        sort_order: filters.sortOrder
      });

      if (filters.languageFilter) {
        params.append('language_filter', filters.languageFilter);
      }
      if (filters.minScore) {
        params.append('min_score', filters.minScore);
      }

      const response = await fetch(
        `${import.meta.env.VITE_API_BASE_URL}/api/repositories/user/${user.username}?${params}`
      );

      if (!response.ok) {
        throw new Error(`Failed to fetch repositories: ${response.status}`);
      }

      const data = await response.json();
      setRepositories(data.repositories);
      setPagination(prev => ({
        ...prev,
        total: data.pagination.total,
        hasMore: data.pagination.has_more
      }));
    } catch (err) {
      console.error("Error fetching repositories:", err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const response = await fetch(
        `${import.meta.env.VITE_API_BASE_URL}/api/repositories/user/${user.username}/stats`
      );

      if (response.ok) {
        const data = await response.json();
        setStats(data);
      }
    } catch (err) {
      console.error("Error fetching stats:", err);
    }
  };

  const fetchRepositoryDetails = async (repoSlug) => {
    try {
      const response = await fetch(
        `${import.meta.env.VITE_API_BASE_URL}/api/repositories/user/${user.username}/repository/${repoSlug}?include_detailed_data=true`
      );

      if (response.ok) {
        const data = await response.json();
        return data.repository;
      }
    } catch (err) {
      console.error("Error fetching repository details:", err);
    }
    return null;
  };

  const handleRepoExpand = async (repoId, repoSlug) => {
    if (expandedRepo === repoId) {
      setExpandedRepo(null);
    } else {
      setExpandedRepo(repoId);
      const repo = repositories.find(r => r.id === repoId);
      if (!repo.file_analysis_details) {
        const details = await fetchRepositoryDetails(repoSlug);
        if (details) {
          setRepositories(prev => 
            prev.map(r => r.id === repoId ? { ...r, ...details } : r)
          );
        }
      }
    }
  };

  const getScoreColor = (score) => {
    if (score >= 80) return "text-emerald-400";
    if (score >= 60) return "text-blue-400";
    if (score >= 40) return "text-amber-400";
    return "text-red-400";
  };

  const getScoreBgColor = (score) => {
    if (score >= 80) return "bg-emerald-500/10 border-emerald-500/30";
    if (score >= 60) return "bg-blue-500/10 border-blue-500/30";
    if (score >= 40) return "bg-amber-500/10 border-amber-500/30";
    return "bg-red-500/10 border-red-500/30";
  };

  const getRepositoryType = (score) => {
    if (score >= 80) return { label: "Flagship Repository", color: "emerald" };
    if (score >= 60) return { label: "Significant Repository", color: "blue" };
    if (score >= 40) return { label: "Support Repository", color: "amber" };
    return { label: "Legacy Repository", color: "red" };
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }));
    setPagination(prev => ({ ...prev, offset: 0 }));
  };

  const loadMore = () => {
    setPagination(prev => ({
      ...prev,
      offset: prev.offset + prev.limit
    }));
  };

  if (loading && repositories.length === 0) {
    return (
      <div className="p-8">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-n-3">Loading repository insights...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-8">
        <div className="bg-red-500/10 border border-red-500/30 rounded-xl p-6 text-center">
          <p className="text-red-400 mb-4">Error loading repositories: {error}</p>
          <button
            onClick={fetchRepositories}
            className="bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded-lg transition-colors"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 bg-gradient-to-br from-slate-900 via-purple-900/20 to-slate-900 min-h-screen">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-r from-blue-500 to-purple-600 flex items-center justify-center">
            <GitBranch className="w-4 h-4 text-white" />
          </div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
            Repository Insights
          </h1>
        </div>
        <p className="text-slate-400">Monitor your codebase health and quality metrics</p>
      </div>

      {/* Stats Overview */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-4">
            <div className="text-2xl font-bold text-blue-400">{stats?.total_repositories || 0}</div>
            <div className="text-slate-400 text-sm">Total Repositories</div>
          </div>
          <div className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-4">
            <div className="text-2xl font-bold text-emerald-400">
              {stats?.average_scores?.overall?.toFixed(1) || 'N/A'}
            </div>
            <div className="text-slate-400 text-sm">Average Score</div>
          </div>
          <div className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-4">
            <div className="text-2xl font-bold text-purple-400">{stats?.total_files_analyzed || 0}</div>
            <div className="text-slate-400 text-sm">Files Analyzed</div>
          </div>
          <div className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-4">
            <div className="text-lg font-bold text-slate-200 truncate">{stats?.top_repository?.name?.split('/')[1] || 'N/A'}</div>
            <div className="text-slate-400 text-sm">Top Repository</div>
          </div>
        </div>
      )}

      {/* Filters */}
      <div className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-xl p-4 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-slate-400 text-sm mb-2">Sort By</label>
            <select
              value={filters.sortBy}
              onChange={(e) => handleFilterChange('sortBy', e.target.value)}
              className="w-full bg-slate-700/50 border border-slate-600 rounded-lg px-3 py-2 text-slate-200 focus:border-blue-500 focus:outline-none"
            >
              <option value="overall_score">Overall Score</option>
              <option value="analyzed_at">Analysis Date</option>
              <option value="repository_name">Repository Name</option>
              <option value="stars">Stars</option>
            </select>
          </div>
          <div>
            <label className="block text-slate-400 text-sm mb-2">Order</label>
            <select
              value={filters.sortOrder}
              onChange={(e) => handleFilterChange('sortOrder', e.target.value)}
              className="w-full bg-slate-700/50 border border-slate-600 rounded-lg px-3 py-2 text-slate-200 focus:border-blue-500 focus:outline-none"
            >
              <option value="desc">Descending</option>
              <option value="asc">Ascending</option>
            </select>
          </div>
          <div>
            <label className="block text-slate-400 text-sm mb-2">Language</label>
            <select
              value={filters.languageFilter}
              onChange={(e) => handleFilterChange('languageFilter', e.target.value)}
              className="w-full bg-slate-700/50 border border-slate-600 rounded-lg px-3 py-2 text-slate-200 focus:border-blue-500 focus:outline-none"
            >
              <option value="">All Languages</option>
              {stats?.languages?.map(lang => (
                <option key={lang.language} value={lang.language}>
                  {lang.language} ({lang.count})
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-slate-400 text-sm mb-2">Min Score</label>
            <input
              type="number"
              min="0"
              max="100"
              value={filters.minScore}
              onChange={(e) => handleFilterChange('minScore', e.target.value)}
              placeholder="0-100"
              className="w-full bg-slate-700/50 border border-slate-600 rounded-lg px-3 py-2 text-slate-200 focus:border-blue-500 focus:outline-none"
            />
          </div>
        </div>
      </div>

      {/* Repository Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {repositories.map((repo) => {
          const repoType = getRepositoryType(repo.overall_score || 0);
          return (
            <div key={repo.id} className="bg-gradient-to-br from-slate-800/60 to-slate-900/60 backdrop-blur-sm border border-slate-700/50 rounded-2xl overflow-hidden hover:border-slate-600/50 transition-all duration-300">
              {/* Repository Header */}
              <div className="p-6">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center gap-2">
                    <GitBranch className="w-5 h-5 text-slate-400" />
                    <h3 className="text-lg font-semibold text-slate-200 truncate">{repo.repository_slug}</h3>
                  </div>
                  <div className={`px-2 py-1 rounded-full text-xs font-medium ${
                    repoType.color === 'emerald' ? 'bg-emerald-500/20 text-emerald-400' :
                    repoType.color === 'blue' ? 'bg-blue-500/20 text-blue-400' :
                    repoType.color === 'amber' ? 'bg-amber-500/20 text-amber-400' :
                    'bg-red-500/20 text-red-400'
                  }`}>
                    {repoType.label}
                  </div>
                </div>

                {/* Metrics Grid */}
                <div className="grid grid-cols-3 gap-4 mb-4">
                  <div className="text-center">
                    <div className="flex items-center justify-center gap-1 mb-1">
                      <Bug className="w-4 h-4 text-slate-400" />
                      <span className="text-slate-400 text-xs">Bugs</span>
                    </div>
                    <div className="text-lg font-bold text-slate-200">{Math.floor(repo.complexity_score / 10)}</div>
                  </div>
                  <div className="text-center">
                    <div className="flex items-center justify-center gap-1 mb-1">
                      <Shield className="w-4 h-4 text-slate-400" />
                      <span className="text-slate-400 text-xs">Vulnerab.</span>
                    </div>
                    <div className="text-lg font-bold text-slate-200">{Math.floor(repo.authenticity_score / 20)}</div>
                  </div>
                  <div className="text-center">
                    <div className="flex items-center justify-center gap-1 mb-1">
                      <Code className="w-4 h-4 text-slate-400" />
                      <span className="text-slate-400 text-xs">Code Sm.</span>
                    </div>
                    <div className="text-lg font-bold text-slate-200">{repo.files_analyzed}</div>
                  </div>
                </div>

                {/* ACID Score */}
                <div className="mb-4">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-slate-400 text-sm">ACID Score</span>
                    <span className={`text-lg font-bold ${getScoreColor(repo.overall_score || 0)}`}>
                      {(repo.overall_score || 0).toFixed(0)}%
                    </span>
                  </div>
                  <div className="w-full bg-slate-700/50 rounded-full h-2">
                    <div 
                      className={`h-2 rounded-full transition-all duration-500 ${
                        (repo.overall_score || 0) >= 80 ? 'bg-gradient-to-r from-emerald-500 to-emerald-400' :
                        (repo.overall_score || 0) >= 60 ? 'bg-gradient-to-r from-blue-500 to-blue-400' :
                        (repo.overall_score || 0) >= 40 ? 'bg-gradient-to-r from-amber-500 to-amber-400' :
                        'bg-gradient-to-r from-red-500 to-red-400'
                      }`}
                      style={{ width: `${repo.overall_score || 0}%` }}
                    ></div>
                  </div>
                </div>

                {/* Repository Info */}
                <div className="flex items-center justify-between text-sm text-slate-400">
                  <div className="flex items-center gap-4">
                    <span>⭐ {repo.stars}</span>
                    <span>🍴 {repo.forks}</span>
                    {repo.primary_language && (
                      <span className="px-2 py-1 bg-blue-500/20 border border-blue-500/30 rounded text-xs text-blue-400">
                        {repo.primary_language}
                      </span>
                    )}
                  </div>
                </div>

                {/* Expand Button */}
                <button
                  onClick={() => handleRepoExpand(repo.id, repo.repository_slug)}
                  className="w-full mt-4 flex items-center justify-center gap-2 py-2 text-slate-400 hover:text-slate-200 transition-colors"
                >
                  <span className="text-sm">View Details</span>
                  {expandedRepo === repo.id ? (
                    <ChevronUp className="w-4 h-4" />
                  ) : (
                    <ChevronDown className="w-4 h-4" />
                  )}
                </button>
              </div>

              {/* Expanded Details */}
              {expandedRepo === repo.id && (
                <div className="border-t border-slate-700/50 p-6 bg-slate-900/30">
                  <div className="grid grid-cols-1 gap-6">
                    {/* Detailed Scores */}
                    <div>
                      <h4 className="text-slate-200 font-semibold mb-3">Analysis Breakdown</h4>
                      <div className="space-y-3">
                        <div className="flex justify-between items-center">
                          <span className="text-slate-400">Quality Score:</span>
                          <span className={`font-semibold ${getScoreColor(repo.quality_score || 0)}`}>
                            {(repo.quality_score || 0).toFixed(1)}/100
                          </span>
                        </div>
                        <div className="flex justify-between items-center">
                          <span className="text-slate-400">Activity Score:</span>
                          <span className={`font-semibold ${getScoreColor(repo.activity_score || 0)}`}>
                            {(repo.activity_score || 0).toFixed(1)}/100
                          </span>
                        </div>
                        <div className="flex justify-between items-center">
                          <span className="text-slate-400">Authenticity Score:</span>
                          <span className={`font-semibold ${getScoreColor(repo.authenticity_score || 0)}`}>
                            {(repo.authenticity_score || 0).toFixed(1)}/100
                          </span>
                        </div>
                        <div className="flex justify-between items-center">
                          <span className="text-slate-400">Complexity Score:</span>
                          <span className={`font-semibold ${getScoreColor(repo.complexity_score || 0)}`}>
                            {(repo.complexity_score || 0).toFixed(1)}/100
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* File Analysis */}
                    <div>
                      <h4 className="text-slate-200 font-semibold mb-3">Code Analysis</h4>
                      <div className="grid grid-cols-2 gap-4 text-sm">
                        <div className="flex justify-between">
                          <span className="text-slate-400">Files Discovered:</span>
                          <span className="text-slate-200">{repo.files_discovered}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-slate-400">Files Analyzed:</span>
                          <span className="text-slate-200">{repo.files_analyzed}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-slate-400">Total Functions:</span>
                          <span className="text-slate-200">{repo.total_functions}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-slate-400">Avg Complexity:</span>
                          <span className="text-slate-200">{(repo.average_complexity || 0).toFixed(1)}</span>
                        </div>
                      </div>
                    </div>

                    {/* Analysis Date */}
                    <div className="text-xs text-slate-500">
                      Last analyzed: {formatDate(repo.analyzed_at)}
                    </div>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Load More */}
      {pagination.hasMore && (
        <div className="text-center mt-8">
          <button
            onClick={loadMore}
            disabled={loading}
            className="bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 disabled:opacity-50 text-white px-8 py-3 rounded-xl transition-all duration-300 font-medium"
          >
            {loading ? "Loading..." : "Load More Repositories"}
          </button>
        </div>
      )}

      {/* Empty State */}
      {repositories.length === 0 && !loading && (
        <div className="text-center py-16">
          <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-gradient-to-r from-blue-500/20 to-purple-600/20 flex items-center justify-center">
            <GitBranch className="w-8 h-8 text-slate-400" />
          </div>
          <h3 className="text-xl font-semibold text-slate-200 mb-2">No Repository Insights Found</h3>
          <p className="text-slate-400 mb-4">
            Complete a repository scan to see detailed analysis results here.
          </p>
        </div>
      )}
    </div>
  );
};

export default RepositoryInsights;