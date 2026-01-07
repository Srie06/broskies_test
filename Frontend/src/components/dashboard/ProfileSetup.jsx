import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { User, Settings } from 'lucide-react';
import { useUser } from '../../contexts/UserContext';
import profileService from '../../services/profileService';

const ProfileSetup = ({ 
  onSetupComplete = () => {},
  initialData = {},
  className = "" 
}) => {
  const navigate = useNavigate();
  const { getUsername } = useUser();
  const [profileCompleted, setProfileCompleted] = useState(false);
  const [isCheckingProfile, setIsCheckingProfile] = useState(true);

  // Get current user
  const currentUser = getUsername() || 'raseen2305';

  // Check profile completion status
  useEffect(() => {
    const checkProfileCompletion = async () => {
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

    checkProfileCompletion();
  }, [currentUser]);

  // Don't render anything if profile is completed
  if (isCheckingProfile) {
    return (
      <div className={`h-full flex items-center justify-center ${className}`}>
        <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  if (profileCompleted) {
    return null; // Hide the component completely when profile is completed
  }

  // Show button view - always show this since we navigate to profile page
  return (
    <div className={`h-full flex flex-col ${className}`}>
      {/* Header */}
      <div className="mb-3">
        <div className="flex items-center space-x-2 mb-2">
          <User className="w-4 h-4 text-blue-500" />
          <h3 className="text-sm font-semibold text-gray-800 dark:text-white">Setup Ranking Profile</h3>
        </div>
        <p className="text-xs text-gray-600 dark:text-gray-400">
          Configure your location and university to participate in regional and university rankings.
        </p>
      </div>

      {/* Content */}
      <div className="flex-1 flex flex-col items-center justify-center space-y-2">
        <div className="w-10 h-10 bg-blue-100 dark:bg-blue-900/30 rounded-full flex items-center justify-center">
          <Settings className="w-5 h-5 text-blue-600 dark:text-blue-400" />
        </div>
        
        <div className="text-center">
          <h4 className="text-sm font-medium text-gray-900 dark:text-white mb-1">
            Profile Not Set Up
          </h4>
          <p className="text-xs text-gray-600 dark:text-gray-400 mb-2">
            Complete your profile to unlock rankings
          </p>
        </div>
      </div>

      {/* Button - Navigate to profile page */}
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
};

export default ProfileSetup;