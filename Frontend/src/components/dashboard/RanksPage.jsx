import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { 
  Trophy, 
  Medal, 
  Crown, 
  Flame,
  Star,
  RefreshCw,
  BarChart3,
  Share2,
  Loader2,
  AlertCircle,
  User,
  ArrowRight
} from "lucide-react";
import { useNavigate } from "react-router-dom";
import rankingsService from "../../services/rankingsService";
import profileService from "../../services/profileService";
import { useUser } from "../../contexts/UserContext";

// Modern Avatar Component with Glass Effect
const Avatar = ({ children, className = "", size = "w-12 h-12", isCurrentUser = false }) => {
  return (
    <div className={`${size} rounded-full flex items-center justify-center text-white font-bold shadow-lg backdrop-blur-sm border-2 ${
      isCurrentUser 
        ? "bg-gradient-to-br from-color-1 to-color-2 border-color-1" 
        : "bg-gradient-to-br from-n-6 to-n-7 border-n-6"
    } ${className}`}>
      {children}
    </div>
  );
};

// Modern Badge Component
const Badge = ({ children, variant = "default", className = "" }) => {
  const variants = {
    default: "bg-n-6 text-n-2",
    purple: "bg-color-1/20 text-color-1 border-color-1/30"
  };
  
  return (
    <span className={`inline-flex items-center px-2 py-1 rounded-md text-xs font-medium border ${variants[variant]} ${className}`}>
      {children}
    </span>
  );
};

// Modern Tab Component
const TabButton = ({ active, onClick, children }) => {
  return (
    <button
      onClick={onClick}
      className={`px-6 py-3 rounded-xl transition-all duration-200 font-medium ${
        active
          ? 'bg-n-6 text-n-1 shadow-lg'
          : 'text-n-3 hover:text-n-1 hover:bg-n-6/50'
      }`}
    >
      {children}
    </button>
  );
};

// Modern Leaderboard Section with Glass UI
const LeaderboardSection = ({ data }) => {
  const getRankIcon = (rank) => {
    if (rank === 1) return <Crown className="w-5 h-5 text-yellow-400" />;
    if (rank === 2) return <Medal className="w-5 h-5 text-gray-300" />;
    if (rank === 3) return <Medal className="w-5 h-5 text-amber-600" />;
    return null;
  };

  const getRankColor = (rank) => {
    if (rank === 1) return "bg-gradient-to-br from-yellow-400 to-yellow-600 border-yellow-300";
    if (rank === 2) return "bg-gradient-to-br from-gray-300 to-gray-500 border-gray-300";
    if (rank === 3) return "bg-gradient-to-br from-amber-600 to-amber-800 border-amber-500";
    return "bg-gradient-to-br from-gray-400 to-gray-600 border-gray-300";
  };

  return (
    <div className="space-y-6">
      {/* Top 3 Podium - Modern Glass Design */}
      <div className="grid grid-cols-3 gap-6 mb-12 items-end">
        {/* 2nd Place */}
        <motion.div 
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="flex flex-col items-center pt-8"
        >
          <div className="relative mb-4">
            <div className={`w-20 h-20 rounded-full flex items-center justify-center text-white font-bold text-lg shadow-xl backdrop-blur-sm border-4 ${getRankColor(2)}`}>
              {data[1]?.avatar}
              <div className="absolute -top-2 -right-2 w-8 h-8 bg-gray-400 dark:bg-gray-500 rounded-full flex items-center justify-center shadow-lg">
                <Medal className="w-4 h-4 text-white" />
              </div>
            </div>
          </div>
          <p className="text-n-1 font-medium mb-1">{data[1]?.name}</p>
          <p className="text-n-3 text-sm">{data[1]?.score.toLocaleString()} pts</p>
        </motion.div>

        {/* 1st Place - Larger */}
        <motion.div 
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="flex flex-col items-center"
        >
          <div className="relative mb-4">
            <div className={`w-24 h-24 rounded-full flex items-center justify-center text-white font-bold text-xl shadow-2xl backdrop-blur-sm border-4 ${getRankColor(1)}`}>
              {data[0]?.avatar}
              <div className="absolute -top-2 -right-2 w-10 h-10 bg-yellow-500 dark:bg-yellow-600 rounded-full flex items-center justify-center shadow-lg">
                <Crown className="w-5 h-5 text-white" />
              </div>
            </div>
          </div>
          <p className="text-n-1 font-medium mb-1">{data[0]?.name}</p>
          <p className="text-n-3 text-sm">{data[0]?.score.toLocaleString()} pts</p>
        </motion.div>

        {/* 3rd Place */}
        <motion.div 
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="flex flex-col items-center pt-8"
        >
          <div className="relative mb-4">
            <div className={`w-20 h-20 rounded-full flex items-center justify-center text-white font-bold text-lg shadow-xl backdrop-blur-sm border-4 ${getRankColor(3)}`}>
              {data[2]?.avatar}
              <div className="absolute -top-2 -right-2 w-8 h-8 bg-amber-700 dark:bg-amber-600 rounded-full flex items-center justify-center shadow-lg">
                <Medal className="w-4 h-4 text-white" />
              </div>
            </div>
          </div>
          <p className="text-n-1 font-medium mb-1">{data[2]?.name}</p>
          <p className="text-n-3 text-sm">{data[2]?.score.toLocaleString()} pts</p>
        </motion.div>
      </div>

      {/* Full Leaderboard List - Glass Card */}
      <motion.div 
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4 }}
        className="bg-n-7/50 backdrop-blur-md rounded-2xl border border-n-6/50 shadow-xl overflow-hidden"
      >
        <div className="divide-y divide-n-6">
          {data.map((entry, index) => (
            <motion.div
              key={entry.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.3, delay: 0.5 + (index * 0.05) }}
              className={`flex items-center gap-4 p-4 transition-all duration-200 hover:bg-n-6/40 ${
                entry.isCurrentUser 
                  ? "bg-color-1/20 backdrop-blur-sm" 
                  : ""
              }`}
            >
              {/* Rank */}
              <div className="flex items-center justify-center w-12">
                {getRankIcon(entry.rank) || (
                  <span className="text-n-3 font-medium">#{entry.rank}</span>
                )}
              </div>

              {/* Avatar */}
              <Avatar 
                isCurrentUser={entry.isCurrentUser}
                className={entry.isCurrentUser ? "ring-2 ring-color-1" : ""}
              >
                {entry.avatar}
              </Avatar>

              {/* Name and Badge */}
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <span className={`font-medium ${entry.isCurrentUser ? "text-color-1" : "text-n-1"}`}>
                    {entry.name}
                  </span>
                  {entry.isCurrentUser && (
                    <Badge variant="purple">
                      <Star className="w-3 h-3 mr-1" />
                      You
                    </Badge>
                  )}
                </div>
              </div>

              {/* Stats */}
              <div className="hidden sm:flex items-center gap-6 text-sm">
                <div className="text-center">
                  <div className="text-n-4 text-xs">Score</div>
                  <div className="text-n-1 font-medium">{entry.score.toLocaleString()}</div>
                </div>
                <div className="text-center">
                  <div className="text-n-4 text-xs">GitHub Streak</div>
                  <div className="flex items-center gap-1 justify-center text-n-1 font-medium">
                    <Flame className="w-4 h-4 text-color-2" />
                    {entry.githubStreak}
                  </div>
                </div>
              </div>
            </motion.div>
          ))}
        </div>

        {/* Action Buttons */}
        <div className="p-4 border-t border-n-6 bg-n-7/50 backdrop-blur-sm">
          <div className="flex gap-2">
            <button className="flex items-center space-x-2 px-4 py-2 bg-n-6/80 hover:bg-n-6 text-n-1 rounded-lg transition-all duration-200 text-sm backdrop-blur-sm border border-n-6 shadow-sm">
              <Share2 className="h-4 w-4" />
              <span>Share</span>
            </button>
            <button className="flex items-center space-x-2 px-4 py-2 bg-n-6/80 hover:bg-n-6 text-n-1 rounded-lg transition-all duration-200 text-sm backdrop-blur-sm border border-n-6 shadow-sm">
              <BarChart3 className="h-4 w-4" />
              <span>View All</span>
            </button>
          </div>
        </div>
      </motion.div>
    </div>
  );
};

const RanksPage = () => {
  const { user, getUsername } = useUser();
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState('district');
  const [isLoading, setIsLoading] = useState(true);
  const [isCheckingProfile, setIsCheckingProfile] = useState(true);
  const [profileCompleted, setProfileCompleted] = useState(false);
  const [error, setError] = useState(null);
  const [rankingsData, setRankingsData] = useState({
    district: [],
    institution: [],
    global: []
  });
  const [userRankings, setUserRankings] = useState({
    district: { rank: null, total: null },
    institution: { rank: null, total: null },
    global: { rank: null, total: null }
  });

  // Get current user
  const currentUser = getUsername() || 'raseen2305'; // Default to raseen2305 for demo

  // Check if user profile is completed
  useEffect(() => {
    const checkProfileCompletion = async () => {
      if (currentUser) {
        try {
          setIsCheckingProfile(true);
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
          
          console.log('RanksPage profile completion check:', {
            fieldsComplete,
            dbComplete,
            finalResult: isComplete
          });
        } catch (error) {
          console.warn('Could not check profile completion:', error);
          setProfileCompleted(false);
        } finally {
          setIsCheckingProfile(false);
        }
      } else {
        setIsCheckingProfile(false);
        setProfileCompleted(false);
      }
    };

    checkProfileCompletion();
  }, [currentUser]);

  useEffect(() => {
    if (profileCompleted) {
      fetchAllRankings();
    }
  }, [profileCompleted]);

  const fetchAllRankings = async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      // First get user data to know their district and university
      let userDistrict = null;
      let userUniversity = null;
      
      if (currentUser) {
        try {
          const userRankingData = await rankingsService.getUserRankings(currentUser);
          userDistrict = userRankingData.user.district;
          userUniversity = userRankingData.user.university;
        } catch (userError) {
          console.warn('Could not fetch user data for filtering:', userError);
        }
      }

      // Fetch all ranking types with proper filtering
      const [globalData, universityData, regionalData] = await Promise.all([
        rankingsService.getGlobalRankings(20),
        rankingsService.getUniversityRankings(userUniversity, 20), // Filter by user's university
        rankingsService.getRegionalRankings(userDistrict, 20)      // Filter by user's district
      ]);

      // Transform data for frontend
      const transformedData = {
        global: rankingsService.transformRankingData(globalData, currentUser),
        institution: rankingsService.transformRankingData(universityData, currentUser),
        district: rankingsService.transformRankingData(regionalData, currentUser)
      };

      setRankingsData(transformedData);

      // If we have a current user, fetch their specific rankings
      if (currentUser) {
        try {
          const userRankingData = await rankingsService.getUserRankings(currentUser);
          setUserRankings({
            global: userRankingData.rankings.global || { rank: null, total: null },
            institution: userRankingData.rankings.university || { rank: null, total: null },
            district: userRankingData.rankings.district || { rank: null, total: null }
          });
        } catch (userError) {
          console.warn('Could not fetch user rankings:', userError);
          // Use fallback rankings from the general data
          setUserRankings({
            global: { rank: 9, total: globalData.total_count },
            institution: { rank: 5, total: 120 },
            district: { rank: 12, total: 450 }
          });
        }
      } else {
        // Use mock rankings if no user
        setUserRankings({
          global: { rank: 9, total: 10000 },
          institution: { rank: 5, total: 120 },
          district: { rank: 12, total: 450 }
        });
      }

    } catch (err) {
      console.error('Error fetching rankings:', err);
      setError(err.message);
      
      // Fallback to mock data
      setRankingsData({
        global: rankingsService.getMockGlobalData(),
        institution: rankingsService.getMockInstitutionData(),
        district: rankingsService.getMockDistrictData()
      });
      
      setUserRankings({
        global: { rank: 9, total: 10000 },
        institution: { rank: 5, total: 120 },
        district: { rank: 12, total: 450 }
      });
    } finally {
      setIsLoading(false);
    }
  };

  const refreshRankings = async () => {
    await fetchAllRankings();
  };

  // Show loading while checking profile
  if (isCheckingProfile) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-n-8 overflow-hidden">
        <div className="text-center">
          <Loader2 className="animate-spin h-12 w-12 text-color-1 mx-auto mb-4" />
          <p className="text-n-2">Checking your profile...</p>
        </div>
      </div>
    );
  }

  // Show profile completion prompt if profile is not completed
  if (!profileCompleted) {
    return (
      <div className="min-h-screen bg-n-8 overflow-hidden">
        {/* Background decorative elements */}
        <div className="absolute inset-0 pointer-events-none">
          <div className="absolute top-0 left-0 w-full h-full bg-gradient-to-br from-color-1/5 via-transparent to-color-4/5 opacity-30" />
          <div className="absolute top-1/3 right-1/4 w-32 h-32 bg-gradient-to-r from-color-2/20 to-color-3/20 rounded-full blur-xl animate-pulse" />
          <div className="absolute bottom-1/3 left-1/4 w-24 h-24 bg-gradient-to-r from-color-5/20 to-color-6/20 rounded-full blur-xl animate-pulse delay-1000" />
        </div>

        <div className="container mx-auto px-4 py-8 max-w-4xl relative z-10">
          <div className="min-h-screen flex items-center justify-center">
            <motion.div
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              className="text-center bg-n-7/50 backdrop-blur-lg rounded-2xl border border-n-6/50 shadow-xl p-8 md:p-12 max-w-2xl"
            >
              <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br from-color-1 to-color-2 rounded-full mb-8 shadow-lg">
                <User className="w-10 h-10 text-white" />
              </div>
              
              <h1 className="text-3xl md:text-4xl font-bold text-n-1 mb-4">
                Complete Your Profile First
              </h1>
              
              <p className="text-n-3 text-lg mb-8 leading-relaxed">
                To view your rankings and compete with others, you need to complete your profile with your university and location information. This helps us calculate your regional and institutional rankings accurately.
              </p>
              
              <div className="space-y-4 mb-8">
                <div className="flex items-center justify-center gap-3 text-n-2">
                  <div className="w-2 h-2 bg-color-1 rounded-full"></div>
                  <span>University & District information required</span>
                </div>
                <div className="flex items-center justify-center gap-3 text-n-2">
                  <div className="w-2 h-2 bg-color-2 rounded-full"></div>
                  <span>Enable regional and institutional rankings</span>
                </div>
                <div className="flex items-center justify-center gap-3 text-n-2">
                  <div className="w-2 h-2 bg-color-3 rounded-full"></div>
                  <span>Connect with developers in your area</span>
                </div>
              </div>
              
              <motion.button
                onClick={() => navigate('/dashboard/profile')}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                className="inline-flex items-center gap-3 px-8 py-4 bg-gradient-to-r from-color-1 to-color-2 text-white font-medium rounded-xl hover:from-color-1/80 hover:to-color-2/80 transition-all duration-200 shadow-lg"
              >
                <User className="w-5 h-5" />
                Complete Profile
                <ArrowRight className="w-5 h-5" />
              </motion.button>
            </motion.div>
          </div>
        </div>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-n-8 overflow-hidden">
        <div className="text-center">
          <Loader2 className="animate-spin h-12 w-12 text-color-1 mx-auto mb-4" />
          <p className="text-n-2">Loading your rankings...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-n-8 overflow-hidden">
        <div className="text-center">
          <AlertCircle className="h-12 w-12 text-color-3 mx-auto mb-4" />
          <p className="text-n-2 mb-4">Failed to load rankings</p>
          <button 
            onClick={refreshRankings}
            className="px-4 py-2 bg-color-1 text-white rounded-lg hover:bg-color-1/80 transition-colors"
          >
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-n-8 overflow-hidden">
      {/* Background decorative elements */}
      <div className="absolute inset-0 pointer-events-none">
        {/* Subtle animated gradient */}
        <div className="absolute top-0 left-0 w-full h-full bg-gradient-to-br from-color-1/5 via-transparent to-color-4/5 opacity-30" />
        
        {/* Floating orbs */}
        <div className="absolute top-1/3 right-1/4 w-32 h-32 bg-gradient-to-r from-color-2/20 to-color-3/20 rounded-full blur-xl animate-pulse" />
        <div className="absolute bottom-1/3 left-1/4 w-24 h-24 bg-gradient-to-r from-color-5/20 to-color-6/20 rounded-full blur-xl animate-pulse delay-1000" />
      </div>

      <div className="container mx-auto px-4 py-8 max-w-6xl relative z-10">
        {/* Header */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-8"
        >
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-color-1 to-color-2 rounded-full mb-6 shadow-lg">
            <Trophy className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-4xl font-bold text-n-1 mb-2">Your Ranking</h1>
          <p className="text-n-3">Track your ranking with others</p>
          {error && (
            <div className="mt-4 p-3 bg-color-3/20 border border-color-3/30 rounded-lg">
              <p className="text-color-3 text-sm">
                ⚠️ Using demo data: {error}
              </p>
            </div>
          )}
          {currentUser && (
            <div className="mt-4 p-3 bg-color-2/20 border border-color-2/30 rounded-lg">
              <p className="text-color-2 text-sm">
                📊 Showing rankings for: {currentUser}
              </p>
            </div>
          )}
        </motion.div>

        {/* Ranking Cards - Glass UI */}
        <motion.div 
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12 max-w-6xl mx-auto"
        >
          <div className="p-8 bg-n-7/50 backdrop-blur-lg rounded-2xl border border-n-6/50 shadow-xl hover:shadow-2xl transition-all duration-300 hover:transform hover:scale-[1.02]">
            <div className="text-center">
              <p className="text-n-2 mb-3">Your District Ranking</p>
              <div className="text-5xl font-bold text-n-1 mb-2">
                #{userRankings.district.rank || 'N/A'}
              </div>
              <p className="text-n-3">
                out of {userRankings.district.total?.toLocaleString() || 'N/A'} Users
              </p>
            </div>
          </div>
          
          <div className="p-8 bg-n-7/50 backdrop-blur-lg rounded-2xl border border-n-6/50 shadow-xl hover:shadow-2xl transition-all duration-300 hover:transform hover:scale-[1.02]">
            <div className="text-center">
              <p className="text-n-2 mb-3">Your Institution Ranking</p>
              <div className="text-5xl font-bold text-n-1 mb-2">
                #{userRankings.institution.rank || 'N/A'}
              </div>
              <p className="text-n-3">
                out of {userRankings.institution.total?.toLocaleString() || 'N/A'} participants
              </p>
            </div>
          </div>

          <div className="p-8 bg-n-7/50 backdrop-blur-lg rounded-2xl border border-n-6/50 shadow-xl hover:shadow-2xl transition-all duration-300 hover:transform hover:scale-[1.02]">
            <div className="text-center">
              <p className="text-n-2 mb-3">Your Global Ranking</p>
              <div className="text-5xl font-bold text-n-1 mb-2">
                #{userRankings.global.rank || 'N/A'}
              </div>
              <p className="text-n-3">
                out of {userRankings.global.total?.toLocaleString() || 'N/A'}+ Users
              </p>
            </div>
          </div>
        </motion.div>

        {/* Leaderboard Section */}
        <div className="max-w-5xl mx-auto">
          {/* Leaderboard Title */}
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="text-center mb-8"
          >
            <h2 className="text-3xl font-bold text-n-1">Leaderboard</h2>
          </motion.div>

          {/* Modern Tabs */}
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="flex justify-center mb-8"
          >
            <div className="bg-n-7/60 backdrop-blur-sm rounded-2xl p-1 flex border border-n-6/50 shadow-lg">
              <TabButton 
                active={activeTab === 'district'} 
                onClick={() => setActiveTab('district')}
              >
                District
              </TabButton>
              <TabButton 
                active={activeTab === 'institution'} 
                onClick={() => setActiveTab('institution')}
              >
                Institution
              </TabButton>
              <TabButton 
                active={activeTab === 'global'} 
                onClick={() => setActiveTab('global')}
              >
                Global
              </TabButton>
            </div>
          </motion.div>

          {/* Leaderboard Content */}
          <LeaderboardSection 
            data={activeTab === 'district' ? rankingsData.district : 
                  activeTab === 'institution' ? rankingsData.institution : 
                  rankingsData.global} 
          />
        </div>
      </div>
    </div>
  );
};

export default RanksPage;