import { useState } from 'react';

const ProfileCard = ({ 
  userProfile = {
    githubUsername: 'johndoe',
    name: 'John Doe',
    avatarUrl: 'https://github.com/identicons/johndoe.png',
    bio: 'Full-stack developer passionate about open source',
    location: 'San Francisco, CA',
    company: 'Tech Corp',
    blog: 'https://johndoe.dev',
    publicRepos: 42,
    followers: 156,
    following: 89,
    createdAt: '2020-01-15T00:00:00Z'
  }
}) => {
  const [imageError, setImageError] = useState(false);

  const handleImageError = () => {
    setImageError(true);
  };

  const getInitials = (name) => {
    return name
      .split(' ')
      .map(word => word.charAt(0))
      .join('')
      .toUpperCase()
      .slice(0, 2);
  };

  return (
    <div className="flex flex-col h-full">
      {/* Compact Profile Header */}
      <div className="flex items-center space-x-3 mb-2">
        {/* Avatar */}
        <div className="flex-shrink-0">
          {!imageError && userProfile.avatarUrl ? (
            <img
              src={userProfile.avatarUrl}
              alt={`${userProfile.name || userProfile.githubUsername}'s avatar`}
              className="w-10 h-10 rounded-full border border-n-6 object-cover"
              onError={handleImageError}
            />
          ) : (
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-color-1 to-color-5 flex items-center justify-center text-n-1 font-semibold text-xs border border-n-6">
              {getInitials(userProfile.name || userProfile.githubUsername)}
            </div>
          )}
        </div>

        {/* Basic Info */}
        <div className="flex-1 min-w-0">
          <h4 className="text-sm font-semibold text-n-1 truncate">
            {userProfile.name || userProfile.githubUsername}
          </h4>
          <p className="text-xs text-n-3 truncate">
            @{userProfile.githubUsername}
          </p>
        </div>
      </div>

      {/* Compact Details */}
      <div className="space-y-1 mb-2">
        {userProfile.bio && (
          <div className="text-xs text-n-3 mb-1">
            <p className="line-clamp-2 leading-relaxed">{userProfile.bio}</p>
          </div>
        )}
        
        {userProfile.company && (
          <div className="flex items-center text-xs text-n-3">
            <svg className="w-3 h-3 mr-1 text-n-4 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" />
            </svg>
            <span className="truncate">{userProfile.company}</span>
          </div>
        )}

        {userProfile.location && (
          <div className="flex items-center text-xs text-n-3">
            <svg className="w-3 h-3 mr-1 text-n-4 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
            <span className="truncate">{userProfile.location}</span>
          </div>
        )}
      </div>

      {/* Compact Stats */}
      <div className="grid grid-cols-3 gap-2 text-center">
        <div className="bg-n-7/30 rounded-lg p-1.5">
          <div className="text-xs font-semibold text-n-1">{userProfile.followers}</div>
          <div className="text-xs text-n-4">Followers</div>
        </div>
        <div className="bg-n-7/30 rounded-lg p-1.5">
          <div className="text-xs font-semibold text-n-1">{userProfile.following}</div>
          <div className="text-xs text-n-4">Following</div>
        </div>
        <div className="bg-n-7/30 rounded-lg p-1.5">
          <div className="text-xs font-semibold text-n-1">{userProfile.publicRepos}</div>
          <div className="text-xs text-n-4">Repos</div>
        </div>
      </div>
    </div>
  );
};

export default ProfileCard;