import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { User, Trophy, MapPin, GraduationCap } from 'lucide-react';
import { useUser } from '../../contexts/UserContext';
import profileService from '../../services/profileService';

const RankingSection = ({ className = "" }) => {
  const navigate = useNavigate();
  const { getUsername } = useUser();
  const [profileCompleted, setProfileCompleted] = useState(false);
  const [isCheckingProfile, setIsCheckingProfile] = useState(true);
  const [rankingData, setRankingData] = useState(null);
  const [isLoadingRankings, setIsLoadingRankings] = useState(false);

  // Get current user
  const currentUser = getUsername() || 'raseen2305';

  // Check profile completion status and fetch rankings
  useEffect(() => {
    const checkProfileAndFetchRankings = async () => {
      if (currentUser) {
        try {
          const profile = await profileService.getProfile(currentUser);
          
          // Primary check: all required fields present
          const fieldsComplete = profile.fullName && 
                                profile.university && 
                                profile.cityDistrict && 
                                profile.bio && 
                                profile.company;
          
          // Fallback: use database profile_completed flag
          const response = await fetch(`http://localhost:8000/api/v3/database/profile/${currentUser}`);
          let dbComplete = false;
          if (response.ok) {
            const data = await response.json();
            dbComplete = data.profile?.profile_completed || false;
          }
          
          // Use either check - if fields are complete OR database says complete
          const isComplete = fieldsComplete || dbComplete;
          setProfileCompleted(isComplete);
          
          // If profile is complete, fetch ranking data
          if (isComplete) {
            await fetchRankingData();
          }
          
        } catch (error) {
          console.warn('Could not check profile completion:', error);
          setProfileCompleted(false);
        } finally {
          setIsCheckingProfile(false);
        }
      } else {
        setIsCheckingProfile(false);
      }
    };

    checkProfileAndFetchRankings();
  }, [currentUser]);

  const fetchRankingData = async () => {
    setIsLoadingRankings(true);
    try {
      // Fetch user's ranking data from the database
      const response = await fetch(`http://localhost:8000/api/v3/database/rankings/${currentUser}`);
      if (response.ok) {
        const data = await response.json();
        setRankingData(data);
      } else {
        // If no ranking data found, set to null
        setRankingData(null);
      }
    } catch (error) {
      console.error('Error fetching ranking data:', error);
      setRankingData(null);
    } finally {
      setIsLoadingRankings(false);
    }
  };

  // Loading state
  if (isCheckingProfile) {
    return (
      <div className={`h-full flex items-center justify-center ${className}`}>
        <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  // Profile not completed - show setup button
  if (!profileCompleted) {
    return (
      <div className={`h-full flex flex-col ${className}`}>
        {/* Content */}
        <div className="flex-1 flex flex-col items-center justify-center space-y-3">
          <div className="w-12 h-12 bg-blue-100 dark:bg-blue-900/30 rounded-full flex items-center justify-center">
            <Trophy className="w-6 h-6 text-blue-600 dark:text-blue-400" />
          </div>
          
          <div className="text-center">
            <h4 className="text-sm font-medium text-gray-900 dark:text-white mb-1">
              Rankings Unavailable
            </h4>
            <p className="text-xs text-gray-600 dark:text-gray-400 mb-3 max-w-[200px]">
              Complete your profile to view regional and university rankings
            </p>
          </div>
        </div>

        {/* Setup Profile Button */}
        <div className="mt-auto">
          <button
            onClick={() => navigate('/dashboard/profile')}
            className="w-full flex items-center justify-center space-x-2 px-3 py-2 text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 rounded-lg transition-colors duration-200"
          >
            <User className="w-4 h-4" />
            <span>Setup Profile</span>
          </button>
        </div>
      </div>
    );
  }

  // Profile completed - show rankings or loading
  if (isLoadingRankings) {
    return (
      <div className={`h-full flex items-center justify-center ${className}`}>
        <div className="text-center">
          <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-500 mx-auto mb-2"></div>
          <p className="text-xs text-gray-600 dark:text-gray-400">Loading rankings...</p>
        </div>
      </div>
    );
  }

  // Show ranking data or no data message
  if (!rankingData || (!rankingData.regional_rank && !rankingData.university_rank && !rankingData.global_rank)) {
    return (
      <div className={`h-full flex flex-col items-center justify-center ${className}`}>
        <div className="text-center">
          <div className="w-12 h-12 bg-gray-100 dark:bg-gray-800 rounded-full flex items-center justify-center mb-3">
            <Trophy className="w-6 h-6 text-gray-400" />
          </div>
          <h4 className="text-sm font-medium text-gray-900 dark:text-white mb-1">
            No Rankings Yet
          </h4>
          <p className="text-xs text-gray-600 dark:text-gray-400">
            Rankings will appear after your first scan
          </p>
        </div>
      </div>
    );
  }

  // Display actual ranking data
  return (
    <div className={`h-full flex flex-col ${className}`}>
      <div className="space-y-3">
        {/* Global Ranking */}
        {rankingData.global_rank && (
          <div className="flex items-center justify-between p-2 bg-gray-50 dark:bg-gray-800/50 rounded-lg">
            <div className="flex items-center space-x-2">
              <Trophy className="w-4 h-4 text-yellow-500" />
              <span className="text-xs font-medium text-gray-700 dark:text-gray-300">Global</span>
            </div>
            <div className="text-right">
              <div className="text-sm font-semibold text-gray-900 dark:text-white">
                #{rankingData.global_rank}
              </div>
              {rankingData.global_score && (
                <div className="text-xs text-gray-500 dark:text-gray-400">
                  {rankingData.global_score} pts
                </div>
              )}
            </div>
          </div>
        )}

        {/* Regional Ranking */}
        {rankingData.regional_rank && (
          <div className="flex items-center justify-between p-2 bg-gray-50 dark:bg-gray-800/50 rounded-lg">
            <div className="flex items-center space-x-2">
              <MapPin className="w-4 h-4 text-green-500" />
              <span className="text-xs font-medium text-gray-700 dark:text-gray-300">Regional</span>
            </div>
            <div className="text-right">
              <div className="text-sm font-semibold text-gray-900 dark:text-white">
                #{rankingData.regional_rank}
              </div>
              {rankingData.regional_score && (
                <div className="text-xs text-gray-500 dark:text-gray-400">
                  {rankingData.regional_score} pts
                </div>
              )}
            </div>
          </div>
        )}

        {/* University Ranking */}
        {rankingData.university_rank && (
          <div className="flex items-center justify-between p-2 bg-gray-50 dark:bg-gray-800/50 rounded-lg">
            <div className="flex items-center space-x-2">
              <GraduationCap className="w-4 h-4 text-blue-500" />
              <span className="text-xs font-medium text-gray-700 dark:text-gray-300">University</span>
            </div>
            <div className="text-right">
              <div className="text-sm font-semibold text-gray-900 dark:text-white">
                #{rankingData.university_rank}
              </div>
              {rankingData.university_score && (
                <div className="text-xs text-gray-500 dark:text-gray-400">
                  {rankingData.university_score} pts
                </div>
              )}
            </div>
          </div>
        )}

        {/* Last Updated */}
        {rankingData.last_updated && (
          <div className="text-center pt-2 border-t border-gray-200 dark:border-gray-700">
            <p className="text-xs text-gray-500 dark:text-gray-400">
              Updated {new Date(rankingData.last_updated).toLocaleDateString()}
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default RankingSection;