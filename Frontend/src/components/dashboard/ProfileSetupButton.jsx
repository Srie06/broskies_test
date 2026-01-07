import { useState } from 'react';
import { User, Settings } from 'lucide-react';
import ProfileSetupModal from './ProfileSetupModal';

const ProfileSetupButton = ({ 
  onSetupComplete = () => {},
  className = "" 
}) => {
  const [isModalOpen, setIsModalOpen] = useState(false);

  const handleSetupSuccess = (profileData) => {
    console.log('Profile setup completed:', profileData);
    onSetupComplete(profileData);
    setIsModalOpen(false);
  };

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

      {/* Button - Always at bottom */}
      <div className="mt-auto">
        <button
          onClick={() => setIsModalOpen(true)}
          className="w-full flex items-center justify-center space-x-2 px-3 py-2 text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 rounded-lg transition-colors duration-200"
        >
          <User className="w-4 h-4" />
          <span>Set Your Profile</span>
        </button>
      </div>

      {/* Profile Setup Modal */}
      <ProfileSetupModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onSuccess={handleSetupSuccess}
      />
    </div>
  );
};

export default ProfileSetupButton;