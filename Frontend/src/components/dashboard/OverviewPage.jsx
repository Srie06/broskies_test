
import { useState, useMemo, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import ScoreWheel from './ScoreWheel';
import ActivityCalendar from './ActivityCalendar';
import { useGitHubData } from '../../hooks/useGitHubData';
import { DashboardSectionErrorBoundary } from './ErrorBoundary';
import { 
  ScoreWheelLoader, 
  ActivityFeedLoader
} from './LoadingState';
import { 
  ProfileFallback, 
  NetworkErrorFallback 
} from './DataFallback';
import { useUser } from '../../contexts/UserContext';

const OverviewPage = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { scanData } = location.state || {};
  const { getUsername } = useUser();
  
  // Check if we have V3 scan data
  const isV3Data = scanData && scanData.detailed_analysis && scanData.discovery_insights;
  
  // Get username from localStorage, scanData, or use default
  const [username] = useState(() => {
    if (scanData?.username) return scanData.username;
    return localStorage.getItem('github_username') || getUsername() || 'raseen2305';
  });

  // Get current user for rankings
  const currentUser = getUsername() || 'raseen2305'; // Default to raseen2305 for demo

  // Check for persisted V3 data first
  const [persistedV3Data, setPersistedV3Data] = useState(() => {
    try {
      const stored = localStorage.getItem('v3_scan_data');
      return stored ? JSON.parse(stored) : null;
    } catch {
      return null;
    }
  });

  // Use V3 data from location state or persisted data
  const activeV3Data = isV3Data ? scanData : persistedV3Data;
  const hasV3Data = Boolean(activeV3Data);

  // Store V3 scan data in localStorage for persistence
  useEffect(() => {
    if (isV3Data) {
      localStorage.setItem('v3_scan_data', JSON.stringify(scanData));
      localStorage.setItem('github_username', scanData.username);
      setPersistedV3Data(scanData);
    }
  }, [isV3Data, scanData]);

  // Database user data state
  const [dbUserData, setDbUserData] = useState(null);
  const [dbUserLoading, setDbUserLoading] = useState(false);

  // User rankings state
  const [userRankings, setUserRankings] = useState({
    global: { rank: null, total: null },
    district: { rank: null, total: null },
    university: { rank: null, total: null }
  });
  const [userRankingsLoading, setUserRankingsLoading] = useState(false);

  // Activity calendar data
  const [activityCalendarData, setActivityCalendarData] = useState([]);
  const [activityLoading, setActivityLoading] = useState(false);
  const [activityError, setActivityError] = useState(null);

  // Check if database data is recent (within last 24 hours)
  const isDbDataRecent = useMemo(() => {
    if (!dbUserData?.scan_date) return false;
    
    const scanDate = new Date(dbUserData.scan_date);
    const now = new Date();
    const hoursDiff = (now - scanDate) / (1000 * 60 * 60);
    
    return hoursDiff < 24; // Consider data recent if less than 24 hours old
  }, [dbUserData]);

  // Check if V3 data is recent (within last 24 hours)
  const isV3DataRecent = useMemo(() => {
    if (!hasV3Data || !activeV3Data?.analysis_completed_at) return false;
    
    const analysisDate = new Date(activeV3Data.analysis_completed_at);
    const now = new Date();
    const hoursDiff = (now - analysisDate) / (1000 * 60 * 60);
    
    return hoursDiff < 24; // Consider data recent if less than 24 hours old
  }, [hasV3Data, activeV3Data]);

  // Fetch GitHub data using the custom hook (only if not V3 data)
  const {
    data: githubData,
    loading,
    error,
    refreshData,
    userProfile,
    repositoryAnalysis,
    languageAnalysis,
    scanResults,
    isDataOutdated
  } = useGitHubData(username, {
    autoFetch: !hasV3Data, // Don't auto-fetch if we have V3 data
    includeActivity: true,
    includeLanguageAnalysis: true
  });

  // Individual loading states for each section
  const [sectionLoadingStates, setSectionLoadingStates] = useState({
    scoreWheel: false,
    profile: false,
    stats: false,
    activity: false
  });

  // Fetch user data from database
  const fetchUserDataFromDB = async () => {
    if (!currentUser) return;
    
    try {
      setDbUserLoading(true);
      
      const response = await fetch(`${import.meta.env.VITE_API_BASE_URL}/api/v3/database/profile/${currentUser}`);
      
      if (response.ok) {
        const data = await response.json();
        setDbUserData(data.profile);
      } else {
        throw new Error(`Failed to fetch user data: ${response.status}`);
      }
    } catch (err) {
      console.error('Error fetching user data from database:', err);
    } finally {
      setDbUserLoading(false);
    }
  };

  // Fetch user rankings from database
  const fetchUserRankings = async () => {
    if (!currentUser) return;
    
    try {
      setUserRankingsLoading(true);
      
      const response = await fetch(`${import.meta.env.VITE_API_BASE_URL}/api/rankings/user/${currentUser}`);
      
      if (response.ok) {
        const data = await response.json();
        setUserRankings({
          global: data.rankings?.global || { rank: null, total: null },
          district: data.rankings?.district || { rank: null, total: null },
          university: data.rankings?.university || { rank: null, total: null }
        });
      }
    } catch (err) {
      console.error('Error fetching user rankings:', err);
    } finally {
      setUserRankingsLoading(false);
    }
  };

  // Fetch user activity data from backend
  const fetchActivityData = async () => {
    if (!currentUser) return;
    
    try {
      setActivityLoading(true);
      setActivityError(null);
      
      const response = await fetch(`${import.meta.env.VITE_API_BASE_URL}/api/v3/scan/user/${currentUser}/activity`);
      
      if (response.ok) {
        const data = await response.json();
        setActivityCalendarData(data.activity_data || []);
      } else {
        throw new Error(`Failed to fetch activity data: ${response.status}`);
      }
    } catch (err) {
      console.error('Error fetching activity data:', err);
      setActivityError(err.message);
      // Set empty array on error
      setActivityCalendarData([]);
    } finally {
      setActivityLoading(false);
    }
  };

  // Fetch user data from database on component mount
  useEffect(() => {
    fetchUserDataFromDB();
    fetchUserRankings();
    fetchActivityData();
  }, [currentUser]);

  // Memoize calculated values for performance
  const overallScore = useMemo(() => {
    if (hasV3Data && activeV3Data.results.length > 0) {
      // Calculate average score from V3 data
      return activeV3Data.results.reduce((sum, repo) => sum + repo.overall_score, 0) / activeV3Data.results.length;
    }
    
    // Use database user data if available
    if (dbUserData?.overall_score) {
      return dbUserData.overall_score;
    }
    
    return scanResults?.evaluation?.overallScore || 
           (repositoryAnalysis ? Math.min(85 + (repositoryAnalysis.totalStars / 10), 100) : 85);
  }, [hasV3Data, activeV3Data, dbUserData, scanResults, repositoryAnalysis]);

  // Memoize profile data for ProfileCard
  const profileData = useMemo(() => {
    // Priority 1: Use database data if available (most reliable)
    if (dbUserData) {
      return {
        githubUsername: dbUserData.github_username,
        name: dbUserData.full_name || dbUserData.github_username,
        avatarUrl: `https://github.com/${dbUserData.github_username}.png`,
        bio: dbUserData.bio, // Direct from database
        location: dbUserData.district,
        company: dbUserData.company,
        blog: dbUserData.blog,
        publicRepos: dbUserData.total_repositories || 0,
        followers: dbUserData.followers !== undefined && dbUserData.followers !== null ? dbUserData.followers : 0,
        following: dbUserData.following !== undefined && dbUserData.following !== null ? dbUserData.following : 0,
        createdAt: dbUserData.github_created_on || new Date().toISOString()
      };
    }
    
    // Priority 2: Use V3 data if available
    if (hasV3Data) {
      const userProfile = activeV3Data.user_profile || {};
      return {
        githubUsername: activeV3Data.username,
        name: userProfile.name || activeV3Data.username,
        avatarUrl: userProfile.avatar_url || `https://github.com/${activeV3Data.username}.png`,
        bio: userProfile.bio, // From V3 GitHub API fetch
        location: userProfile.location,
        company: userProfile.company,
        blog: userProfile.blog,
        publicRepos: userProfile.public_repos || activeV3Data.discovery_insights.total_repositories,
        followers: userProfile.followers !== undefined ? userProfile.followers : 0,
        following: userProfile.following !== undefined ? userProfile.following : 0,
        createdAt: userProfile.created_at || new Date().toISOString()
      };
    }
    
    // Priority 3: Fallback to GitHub hook data (least reliable)
    if (!userProfile) return null;
    
    return {
      githubUsername: userProfile.githubUsername,
      name: userProfile.name || userProfile.githubUsername,
      avatarUrl: userProfile.avatarUrl,
      bio: userProfile.bio,
      location: userProfile.location,
      company: userProfile.company,
      blog: userProfile.blog,
      publicRepos: userProfile.publicRepos || 0,
      followers: userProfile.followers !== undefined && userProfile.followers !== null ? userProfile.followers : 0,
      following: userProfile.following !== undefined && userProfile.following !== null ? userProfile.following : 0,
      createdAt: userProfile.createdAt
    };
  }, [hasV3Data, activeV3Data, dbUserData, userProfile]);

  // Memoize stats data for StatsSegments
  const statsData = useMemo(() => {
    if (hasV3Data) {
      // Get primary language from V3 data
      const languageStats = Object.entries(activeV3Data.discovery_insights.language_distribution)
        .sort(([,a], [,b]) => b - a);
      const primaryLanguage = languageStats.length > 0 ? languageStats[0][0] : 'Unknown';
      const userProfile = activeV3Data.user_profile || {};
      
      return {
        publicRepos: userProfile.public_repos || activeV3Data.discovery_insights.total_repositories,
        primaryLanguage: primaryLanguage,
        followers: userProfile.followers !== undefined ? userProfile.followers : 'Not available',
        lastScan: activeV3Data.analysis_completed_at
      };
    }
    
    // Use database data if available
    if (dbUserData) {
      return {
        publicRepos: dbUserData.total_repositories || 0,
        primaryLanguage: dbUserData.primary_language || 'Not specified',
        followers: dbUserData.followers !== undefined && dbUserData.followers !== null ? dbUserData.followers : 'Not available',
        lastScan: dbUserData.scan_date || new Date().toISOString()
      };
    }
    
    if (repositoryAnalysis && userProfile) {
      return {
        publicRepos: userProfile.publicRepos || 0,
        primaryLanguage: languageAnalysis?.primaryLanguage || repositoryAnalysis.primaryLanguage || 'JavaScript',
        followers: userProfile.followers !== undefined && userProfile.followers !== null ? userProfile.followers : 'Not available',
        lastScan: githubData?.lastUpdated || new Date().toISOString()
      };
    }
    
    return {
      publicRepos: 0,
      primaryLanguage: 'Not available',
      followers: 'Not available',
      lastScan: new Date().toISOString()
    };
  }, [hasV3Data, activeV3Data, dbUserData, repositoryAnalysis, userProfile, languageAnalysis, githubData]);

  // Section-specific retry handlers
  const handleSectionRetry = async (sectionName) => {
    setSectionLoadingStates(prev => ({ ...prev, [sectionName]: true }));
    
    try {
      await refreshData();
    } catch (error) {
      console.error(`Failed to retry ${sectionName}:`, error);
    } finally {
      setSectionLoadingStates(prev => ({ ...prev, [sectionName]: false }));
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-n-8 p-4 sm:p-6 lg:p-8 relative overflow-hidden">
      {/* Background decorative elements */}
      <div className="absolute inset-0 pointer-events-none">
        {/* Subtle animated gradient */}
        <div className="absolute top-0 left-0 w-full h-full bg-gradient-to-br from-blue-50/50 via-transparent to-purple-50/50 dark:from-color-1/5 dark:via-transparent dark:to-color-4/5 opacity-30" />
        
        {/* Floating orbs */}
        <div className="absolute top-1/3 right-1/4 w-32 h-32 bg-gradient-to-r from-blue-100/40 to-purple-100/40 dark:from-color-2/20 dark:to-color-3/20 rounded-full blur-xl animate-pulse" />
        <div className="absolute bottom-1/3 left-1/4 w-24 h-24 bg-gradient-to-r from-purple-100/40 to-pink-100/40 dark:from-color-5/20 dark:to-color-6/20 rounded-full blur-xl animate-pulse delay-1000" />
      </div>

      {/* Page Header */}
      <div className="mb-8 relative z-10">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-3xl lg:text-4xl font-bold text-gray-900 dark:text-n-1 mb-2">
              {hasV3Data ? `${activeV3Data.username}'s Analysis` : 
               dbUserData ? `${dbUserData.github_username}'s Dashboard` : 
               'Dashboard Overview'}
            </h1>
            <p className="text-gray-600 dark:text-n-3 text-sm sm:text-base">
              {hasV3Data 
                ? `Comprehensive analysis of ${activeV3Data.discovery_insights.total_repositories} repositories with ${(activeV3Data.detailed_analysis?.success_rate || 0).toFixed(1)}% success rate`
                : dbUserData
                ? `Showing data for ${dbUserData.total_repositories || 0} repositories • Last scan: ${new Date(dbUserData.scan_date || Date.now()).toLocaleDateString()}`
                : 'Your GitHub analytics and performance metrics at a glance'
              }
            </p>
          </div>
          
          {/* Refresh Button */}
          <button
            onClick={() => {
              refreshData();
              fetchUserDataFromDB();
              fetchUserRankings();
              fetchActivityData();
            }}
            disabled={loading || dbUserLoading || userRankingsLoading || activityLoading}
            className="px-4 py-2 bg-gradient-to-r from-blue-500 to-purple-500 dark:from-color-1 dark:to-color-2 hover:from-blue-600 hover:to-purple-600 dark:hover:from-color-1/80 dark:hover:to-color-2/80 text-white rounded-lg transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 shadow-lg hover:shadow-xl transform hover:scale-105 whitespace-nowrap"
          >
            <svg 
              className={`w-4 h-4 ${loading || dbUserLoading || userRankingsLoading || activityLoading ? 'animate-spin' : ''}`} 
              fill="none" 
              stroke="currentColor" 
              viewBox="0 0 24 24"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
            <span className="hidden sm:inline">
              {hasV3Data ? 'V3 Data Loaded' : loading || dbUserLoading || userRankingsLoading || activityLoading ? 'Loading...' : 'Refresh Data'}
            </span>
            <span className="sm:hidden">
              {hasV3Data ? 'V3' : loading || dbUserLoading || userRankingsLoading || activityLoading ? '...' : 'Refresh'}
            </span>
          </button>
        </div>
        
        {/* Global Error Message */}
        {error && (
          <div className="mt-4 p-4 bg-red-50 dark:bg-color-3/20 border border-red-200 dark:border-color-3/30 rounded-lg backdrop-blur-sm">
            <div className="flex items-start space-x-3">
              <svg className="w-5 h-5 text-red-500 dark:text-color-3 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
              </svg>
              <div>
                <p className="text-red-700 dark:text-color-3 text-sm font-medium">Failed to load dashboard data</p>
                <p className="text-red-600 dark:text-color-3/80 text-xs mt-1">{error}</p>
                <button
                  onClick={refreshData}
                  className="mt-2 text-xs bg-red-600 dark:bg-color-3 hover:bg-red-700 dark:hover:bg-color-3/80 text-white px-2 py-1 rounded transition-colors duration-200"
                >
                  Try Again
                </button>
              </div>
            </div>
          </div>
        )}
        
        {/* Data Outdated Warning */}
        {isDataOutdated && !loading && !error && !hasV3Data && !isDbDataRecent && !isV3DataRecent && (
          <div className="mt-4 p-4 bg-amber-50 dark:bg-color-2/20 border border-amber-200 dark:border-color-2/30 rounded-lg backdrop-blur-sm">
            <div className="flex items-start space-x-3">
              <svg className="w-5 h-5 text-amber-500 dark:text-color-2 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
              </svg>
              <div>
                <p className="text-amber-700 dark:text-color-2 text-sm font-medium">Data may be outdated</p>
                <p className="text-amber-600 dark:text-color-2/80 text-xs mt-1">Click "Refresh Data" to get the latest information.</p>
              </div>
            </div>
          </div>
        )}
      </div>
      
      {/* Modern Dashboard Layout - Score & Rankings Focused */}
      <div className="space-y-6 relative z-10">
        
        {/* Hero Section - Score & Rankings Compact */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          
          {/* Overall Score - Compact */}
          <div className="lg:col-span-2 bg-gradient-to-br from-white to-gray-50 dark:from-n-7/80 dark:to-n-7/40 backdrop-blur-sm rounded-xl shadow-lg border border-gray-200 dark:border-n-6/50 p-6 hover:shadow-xl transition-all duration-300 hover:transform hover:scale-[1.02] relative overflow-hidden">
            {/* Decorative background */}
            <div className="absolute inset-0 bg-gradient-to-br from-blue-500/5 to-purple-500/5 dark:from-color-1/10 dark:to-color-2/10"></div>
            <div className="absolute top-2 right-2 w-12 h-12 bg-gradient-to-br from-blue-100/50 to-purple-100/50 dark:from-color-1/20 dark:to-color-2/20 rounded-full blur-lg"></div>
            
            <div className="relative z-10">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-bold text-gray-900 dark:text-n-1">Overall Score</h2>
                <div className={`w-2 h-2 rounded-full ${loading || sectionLoadingStates.scoreWheel ? 'bg-blue-500 dark:bg-color-2' : 'bg-green-500 dark:bg-color-4'} animate-pulse`}></div>
              </div>
              
              <div className="flex items-center justify-center py-4">
                <DashboardSectionErrorBoundary sectionName="Score Wheel">
                  {loading || sectionLoadingStates.scoreWheel ? (
                    <ScoreWheelLoader size="medium" />
                  ) : error ? (
                    <NetworkErrorFallback onRetry={() => handleSectionRetry('scoreWheel')} />
                  ) : (
                    <div className="text-center">
                      <ScoreWheel 
                        score={Math.round(overallScore)} 
                        size="medium" 
                        showLabel={true}
                        className="drop-shadow-lg mb-2"
                      />
                      <p className="text-xs text-gray-600 dark:text-n-4 font-medium">
                        {hasV3Data ? 'V3 Analysis' : 'GitHub Analysis'}
                      </p>
                    </div>
                  )}
                </DashboardSectionErrorBoundary>
              </div>
            </div>
          </div>

          {/* Rankings - Enhanced Grid Structure */}
          <div className="md:col-span-1 lg:col-span-3 bg-gradient-to-br from-white via-green-50/20 to-blue-50/20 dark:from-n-7/90 dark:via-green-900/5 dark:to-blue-900/5 backdrop-blur-sm rounded-xl shadow-xl border border-green-200/40 dark:border-n-6/50 p-6 hover:shadow-2xl transition-all duration-500 hover:transform hover:scale-[1.02] cursor-pointer relative overflow-hidden"
               onClick={() => navigate('/dashboard/ranks')}>
            {/* Enhanced Decorative background */}
            <div className="absolute inset-0 bg-gradient-to-br from-green-500/6 to-blue-500/6 dark:from-color-4/12 dark:to-color-1/12"></div>
            <div className="absolute top-0 right-0 w-24 h-24 bg-gradient-to-bl from-green-200/30 to-blue-200/30 dark:from-color-4/20 dark:to-color-1/20 rounded-full blur-2xl"></div>
            <div className="absolute bottom-0 left-0 w-20 h-20 bg-gradient-to-tr from-blue-200/25 to-green-200/25 dark:from-color-1/15 dark:to-color-4/15 rounded-full blur-xl"></div>
            
            {/* Grid pattern overlay */}
            <div className="absolute inset-0 opacity-5 dark:opacity-10">
              <div className="grid grid-cols-8 grid-rows-6 h-full w-full">
                {Array.from({ length: 48 }).map((_, i) => (
                  <div key={i} className="border border-gray-300 dark:border-n-5"></div>
                ))}
              </div>
            </div>
            
            <div className="relative z-10">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                  <div className="p-2 bg-gradient-to-br from-green-500/20 to-blue-500/20 dark:from-color-4/30 dark:to-color-1/30 rounded-lg">
                    <svg className="w-5 h-5 text-green-600 dark:text-color-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
                    </svg>
                  </div>
                  <h2 className="text-lg font-bold text-gray-900 dark:text-n-1">Your Rankings</h2>
                </div>
                <div className="flex items-center space-x-2">
                  <div className={`w-2 h-2 rounded-full ${userRankingsLoading ? 'bg-blue-500 dark:bg-color-2' : 'bg-green-500 dark:bg-color-4'} animate-pulse shadow-lg`}></div>
                  <svg className="w-4 h-4 text-gray-400 dark:text-n-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                  </svg>
                </div>
              </div>
              
              <DashboardSectionErrorBoundary sectionName="Rankings">
                {userRankingsLoading ? (
                  <div className="animate-pulse">
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                      {[1, 2, 3].map(i => (
                        <div key={i} className="bg-gray-200 dark:bg-n-6 rounded-lg h-20"></div>
                      ))}
                    </div>
                  </div>
                ) : !dbUserData?.profile_completed ? (
                  <div className="text-center py-8">
                    <div className="w-16 h-16 mx-auto mb-4 bg-gradient-to-br from-blue-100 to-purple-100 dark:from-blue-900/30 dark:to-purple-900/30 rounded-2xl flex items-center justify-center">
                      <svg className="w-8 h-8 text-blue-600 dark:text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                      </svg>
                    </div>
                    <h3 className="text-sm text-gray-700 dark:text-n-2 font-semibold mb-1">Complete Your Profile</h3>
                    <p className="text-xs text-gray-500 dark:text-n-4 mb-4">
                      Fill out your profile to participate in rankings
                    </p>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        navigate('/dashboard/profile');
                      }}
                      className="bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 text-white px-4 py-2 rounded-lg transition-all duration-300 font-medium text-sm shadow-lg hover:shadow-xl transform hover:scale-105"
                    >
                      Complete Profile
                    </button>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                    {/* Global Ranking */}
                    <div className="group relative bg-gradient-to-br from-blue-50/80 to-blue-100/80 dark:from-blue-900/25 dark:to-blue-800/25 rounded-xl p-4 border border-blue-200/60 dark:border-blue-700/40 hover:shadow-lg transition-all duration-300 hover:transform hover:scale-105">
                      {/* Header with icon */}
                      <div className="flex items-center justify-between mb-3">
                        <div className="p-2 bg-blue-500/10 dark:bg-blue-500/20 rounded-lg">
                          <svg className="w-4 h-4 text-blue-600 dark:text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3.055 11H5a2 2 0 012 2v1a2 2 0 002 2 2 2 0 012 2v2.945M8 3.935V5.5A2.5 2.5 0 0010.5 8h.5a2 2 0 012 2 2 2 0 104 0 2 2 0 012-2h1.064M15 20.488V18a2 2 0 012-2h3.064" />
                          </svg>
                        </div>
                        <div className="w-1 h-1 bg-blue-400 rounded-full animate-pulse"></div>
                      </div>
                      
                      <h4 className="text-xs font-bold text-blue-700 dark:text-blue-300 mb-2 uppercase tracking-wider">Global Rank</h4>
                      
                      {userRankings.global.rank ? (
                        <div className="space-y-1">
                          <div className="flex items-baseline space-x-1">
                            <span className="text-2xl font-bold text-blue-800 dark:text-blue-200">#{userRankings.global.rank}</span>
                            <span className="text-xs text-blue-600 dark:text-blue-400">rank</span>
                          </div>
                          <div className="text-xs text-blue-600 dark:text-blue-400 bg-blue-100/50 dark:bg-blue-900/30 px-2 py-1 rounded-full">
                            of {userRankings.global.total} developers
                          </div>
                        </div>
                      ) : (
                        <div className="text-xs text-blue-600 dark:text-blue-400 font-medium bg-blue-100/50 dark:bg-blue-900/30 px-2 py-1 rounded-full">
                          Not ranked yet
                        </div>
                      )}
                    </div>

                    {/* District Ranking */}
                    <div className="group relative bg-gradient-to-br from-green-50/80 to-green-100/80 dark:from-green-900/25 dark:to-green-800/25 rounded-xl p-4 border border-green-200/60 dark:border-green-700/40 hover:shadow-lg transition-all duration-300 hover:transform hover:scale-105">
                      {/* Header with icon */}
                      <div className="flex items-center justify-between mb-3">
                        <div className="p-2 bg-green-500/10 dark:bg-green-500/20 rounded-lg">
                          <svg className="w-4 h-4 text-green-600 dark:text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" />
                          </svg>
                        </div>
                        <div className="w-1 h-1 bg-green-400 rounded-full animate-pulse"></div>
                      </div>
                      
                      <h4 className="text-xs font-bold text-green-700 dark:text-green-300 mb-2 uppercase tracking-wider">District Rank</h4>
                      
                      {userRankings.district.rank ? (
                        <div className="space-y-1">
                          <div className="flex items-baseline space-x-1">
                            <span className="text-2xl font-bold text-green-800 dark:text-green-200">#{userRankings.district.rank}</span>
                            <span className="text-xs text-green-600 dark:text-green-400">rank</span>
                          </div>
                          <div className="text-xs text-green-600 dark:text-green-400 bg-green-100/50 dark:bg-green-900/30 px-2 py-1 rounded-full">
                            of {userRankings.district.total} developers
                          </div>
                        </div>
                      ) : (
                        <div className="text-xs text-green-600 dark:text-green-400 font-medium bg-green-100/50 dark:bg-green-900/30 px-2 py-1 rounded-full">
                          Not ranked yet
                        </div>
                      )}
                    </div>

                    {/* University Ranking */}
                    <div className="group relative bg-gradient-to-br from-purple-50/80 to-purple-100/80 dark:from-purple-900/25 dark:to-purple-800/25 rounded-xl p-4 border border-purple-200/60 dark:border-purple-700/40 hover:shadow-lg transition-all duration-300 hover:transform hover:scale-105">
                      {/* Header with icon */}
                      <div className="flex items-center justify-between mb-3">
                        <div className="p-2 bg-purple-500/10 dark:bg-purple-500/20 rounded-lg">
                          <svg className="w-4 h-4 text-purple-600 dark:text-purple-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 14l9-5-9-5-9 5 9 5z" />
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 14l6.16-3.422a12.083 12.083 0 01.665 6.479A11.952 11.952 0 0012 20.055a11.952 11.952 0 00-6.824-2.998 12.078 12.078 0 01.665-6.479L12 14z" />
                          </svg>
                        </div>
                        <div className="w-1 h-1 bg-purple-400 rounded-full animate-pulse"></div>
                      </div>
                      
                      <h4 className="text-xs font-bold text-purple-700 dark:text-purple-300 mb-2 uppercase tracking-wider">University Rank</h4>
                      
                      {userRankings.university?.rank ? (
                        <div className="space-y-1">
                          <div className="flex items-baseline space-x-1">
                            <span className="text-2xl font-bold text-purple-800 dark:text-purple-200">
                              #{userRankings.university.rank}
                            </span>
                            <span className="text-xs text-purple-600 dark:text-purple-400">rank</span>
                          </div>
                          <div className="text-xs text-purple-600 dark:text-purple-400 bg-purple-100/50 dark:bg-purple-900/30 px-2 py-1 rounded-full">
                            of {userRankings.university.total} developers
                          </div>
                        </div>
                      ) : (
                        <div className="text-xs text-purple-600 dark:text-purple-400 font-medium bg-purple-100/50 dark:bg-purple-900/30 px-2 py-1 rounded-full">
                          Not ranked yet
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </DashboardSectionErrorBoundary>
              
              {/* View Leaderboard Button - Only show if profile is completed */}
              {dbUserData?.profile_completed && (
                <div className="mt-4 text-center">
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      navigate('/dashboard/ranks');
                    }}
                    className="inline-flex items-center space-x-2 px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 bg-gray-100 dark:bg-gray-800/50 hover:bg-gray-200 dark:hover:bg-gray-700/50 border border-gray-300 dark:border-gray-600 rounded-lg transition-all duration-200 hover:shadow-md"
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                    </svg>
                    <span>View Leaderboard</span>
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Secondary Information Row */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          
          {/* Combined Profile & Statistics */}
          <div className="bg-white dark:bg-n-7/50 backdrop-blur-sm rounded-xl shadow-lg border border-gray-200 dark:border-n-6/50 p-6 hover:shadow-xl transition-all duration-300 hover:transform hover:scale-[1.02]">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900 dark:text-n-1">Profile & Statistics</h3>
              <div className={`w-2 h-2 rounded-full ${loading || sectionLoadingStates.profile || sectionLoadingStates.stats ? 'bg-blue-500 dark:bg-color-2' : 'bg-purple-500 dark:bg-color-1'} animate-pulse`}></div>
            </div>
            
            <div className="h-40 overflow-hidden">
              <DashboardSectionErrorBoundary sectionName="Profile & Statistics">
                {loading || sectionLoadingStates.profile || sectionLoadingStates.stats ? (
                  <div className="animate-pulse space-y-4">
                    <div className="flex items-center space-x-3">
                      <div className="w-12 h-12 bg-gray-200 dark:bg-n-6 rounded-full"></div>
                      <div className="flex-1 space-y-2">
                        <div className="h-4 bg-gray-200 dark:bg-n-6 rounded w-3/4"></div>
                        <div className="h-3 bg-gray-200 dark:bg-n-6 rounded w-1/2"></div>
                      </div>
                    </div>
                    <div className="grid grid-cols-3 gap-3">
                      <div className="h-8 bg-gray-200 dark:bg-n-6 rounded"></div>
                      <div className="h-8 bg-gray-200 dark:bg-n-6 rounded"></div>
                      <div className="h-8 bg-gray-200 dark:bg-n-6 rounded"></div>
                    </div>
                  </div>
                ) : error ? (
                  <NetworkErrorFallback onRetry={() => handleSectionRetry('profile')} />
                ) : profileData ? (
                  <div className="space-y-2">
                    {/* Profile Header - More Compact */}
                    <div className="flex items-center space-x-2">
                      <div className="flex-shrink-0">
                        <img
                          src={profileData.avatarUrl}
                          alt={`${profileData.name}'s avatar`}
                          className="w-8 h-8 rounded-full border border-n-6 object-cover"
                          onError={(e) => {
                            e.target.src = `https://ui-avatars.com/api/?name=${encodeURIComponent(profileData.name || profileData.githubUsername)}&background=6366f1&color=fff`;
                          }}
                        />
                      </div>
                      <div className="flex-1 min-w-0">
                        <h4 className="text-sm font-semibold text-gray-900 dark:text-n-1 truncate leading-tight">
                          {profileData.name || profileData.githubUsername}
                        </h4>
                        <p className="text-xs text-gray-600 dark:text-n-3 truncate leading-tight">
                          @{profileData.githubUsername}
                        </p>
                      </div>
                    </div>

                    {/* Bio Section - Prominent Display */}
                    {profileData.bio ? (
                      <div className="bg-gray-50 dark:bg-n-6/30 rounded-md p-2">
                        <p className="text-xs text-gray-700 dark:text-n-2 leading-tight line-clamp-2 font-medium">
                          {profileData.bio}
                        </p>
                      </div>
                    ) : (
                      <div className="bg-gray-50 dark:bg-n-6/30 rounded-md p-2">
                        <p className="text-xs text-gray-500 dark:text-n-4 leading-tight italic">
                          No bio available
                        </p>
                      </div>
                    )}

                    {/* Key Statistics Grid - More Compact */}
                    <div className="grid grid-cols-3 gap-1.5">
                      <div className="bg-blue-50 dark:bg-blue-900/20 rounded-md p-1 text-center">
                        <div className="text-sm font-bold text-blue-700 dark:text-blue-300 leading-tight">
                          {profileData.publicRepos}
                        </div>
                        <div className="text-xs text-blue-600 dark:text-blue-400 leading-tight">Repos</div>
                      </div>
                      <div className="bg-green-50 dark:bg-green-900/20 rounded-md p-1 text-center">
                        <div className="text-sm font-bold text-green-700 dark:text-green-300 leading-tight">
                          {profileData.followers !== 'Not available' ? profileData.followers : '0'}
                        </div>
                        <div className="text-xs text-green-600 dark:text-green-400 leading-tight">Followers</div>
                      </div>
                      <div className="bg-purple-50 dark:bg-purple-900/20 rounded-md p-1 text-center">
                        <div className="text-sm font-bold text-purple-700 dark:text-purple-300 leading-tight">
                          {profileData.following !== 'Not available' ? profileData.following : '0'}
                        </div>
                        <div className="text-xs text-purple-600 dark:text-purple-400 leading-tight">Following</div>
                      </div>
                    </div>

                    {/* Bottom Info - Single Line */}
                    <div className="flex items-center justify-between text-xs text-gray-500 dark:text-n-4">
                      <div className="flex items-center">
                        <svg className="w-3 h-3 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                        </svg>
                        <span>Dec 2025</span>
                      </div>
                      
                      {/* Primary Language Badge */}
                      {statsData.primaryLanguage && statsData.primaryLanguage !== 'Not available' && (
                        <span className="inline-flex items-center px-1.5 py-0.5 rounded-full text-xs font-medium bg-indigo-100 dark:bg-indigo-900/30 text-indigo-700 dark:text-indigo-300">
                          <div className="w-1.5 h-1.5 bg-indigo-500 rounded-full mr-1"></div>
                          {statsData.primaryLanguage}
                        </span>
                      )}
                    </div>
                  </div>
                ) : (
                  <ProfileFallback onRetry={() => handleSectionRetry('profile')} />
                )}
              </DashboardSectionErrorBoundary>
            </div>
          </div>

          {/* Activity Calendar - Full Width on Mobile */}
          <div className="bg-white dark:bg-n-7/50 backdrop-blur-sm rounded-xl shadow-lg border border-gray-200 dark:border-n-6/50 p-6 hover:shadow-xl transition-all duration-300 hover:transform hover:scale-[1.02]">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900 dark:text-n-1">Activity</h3>
              <div className={`w-2 h-2 rounded-full ${loading || sectionLoadingStates.activity ? 'bg-blue-500 dark:bg-color-2' : 'bg-orange-500 dark:bg-color-2'} animate-pulse`}></div>
            </div>
            <div className="h-40 overflow-hidden">
              <DashboardSectionErrorBoundary sectionName="Activity Calendar">
                {loading || sectionLoadingStates.activity || activityLoading ? (
                  <ActivityFeedLoader />
                ) : activityError ? (
                  <div className="flex items-center justify-center h-full">
                    <div className="text-center">
                      <div className="text-xl mb-2">⚠️</div>
                      <p className="text-xs text-gray-600 dark:text-n-4 font-medium">Failed to load</p>
                      <button
                        onClick={fetchActivityData}
                        className="text-xs bg-blue-500 hover:bg-blue-600 text-white px-2 py-1 rounded mt-1 transition-colors"
                      >
                        Retry
                      </button>
                    </div>
                  </div>
                ) : activityCalendarData.length > 0 ? (
                  <ActivityCalendar 
                    activityData={activityCalendarData}
                    className="h-full"
                  />
                ) : hasV3Data && activeV3Data.activity_data ? (
                  <ActivityCalendar 
                    activityData={activeV3Data.activity_data}
                    className="h-full"
                  />
                ) : (
                  <div className="flex items-center justify-center h-full">
                    <div className="text-center">
                      <div className="text-xl mb-1">📅</div>
                      <p className="text-xs text-gray-600 dark:text-n-4">No activity data</p>
                    </div>
                  </div>
                )}
              </DashboardSectionErrorBoundary>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default OverviewPage;