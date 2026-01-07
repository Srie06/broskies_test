
import { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useUser } from '../../contexts/UserContext';
import profileService from '../../services/profileService';

const Sidebar = ({ activeSection, onNavigate, isCollapsed, onToggleCollapse, isExternalUser = false }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, getUsername } = useUser();
  const [isMobile, setIsMobile] = useState(false);
  const [isHoveringSidebar, setIsHoveringSidebar] = useState(false);
  const [userManuallyCollapsed, setUserManuallyCollapsed] = useState(false);
  const [profileCompleted, setProfileCompleted] = useState(false);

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
                                profile.state && 
                                profile.country;
          
          // Fallback: use database profile_completed flag
          // Note: We need to get the raw profile data for this
          const response = await fetch(`http://localhost:8000/api/v3/database/profile/${currentUser}`);
          let dbComplete = false;
          if (response.ok) {
            const data = await response.json();
            dbComplete = data.profile?.profile_completed || false;
          }
          
          // Use either check - if fields are complete OR database says complete
          const isComplete = fieldsComplete || dbComplete;
          setProfileCompleted(isComplete);
          
          console.log('Profile completion check:', {
            fieldsComplete,
            dbComplete,
            finalResult: isComplete
          });
        } catch (error) {
          console.warn('Could not check profile completion:', error);
          setProfileCompleted(false);
        }
      }
    };

    checkProfileCompletion();
  }, [currentUser]);

  const navigationItems = [
    { 
      id: 'overview', 
      label: 'Overview', 
      path: '/dashboard/overview', 
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
        </svg>
      ),
      bgColor: 'bg-blue-500',
      textColor: 'text-blue-700 dark:text-blue-400',
      hoverBg: 'bg-blue-50 dark:bg-blue-900/20'
    },
    { 
      id: 'language', 
      label: 'Language', 
      path: '/dashboard/language', 
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
        </svg>
      ),
      bgColor: 'bg-green-500',
      textColor: 'text-green-700 dark:text-green-400',
      hoverBg: 'bg-green-50 dark:bg-green-900/20'
    },
    // Repository Insights - only show for internal users
    ...(!isExternalUser ? [{ 
      id: 'repo', 
      label: 'Repository Insights', 
      path: '/dashboard/repo', 
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0zM10 7v3m0 0v3m0-3h3m-3 0H7" />
        </svg>
      ),
      bgColor: 'bg-purple-500',
      textColor: 'text-purple-700 dark:text-purple-400',
      hoverBg: 'bg-purple-50 dark:bg-purple-900/20'
    }] : []),
    // Profile and Rankings - only show for internal users
    ...(!isExternalUser ? [
      { 
        id: 'profile', 
        label: profileCompleted ? 'Edit Profile' : 'Profile', 
        path: '/dashboard/profile', 
        icon: (
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
          </svg>
        ),
        bgColor: 'bg-pink-500',
        textColor: 'text-pink-700 dark:text-pink-400',
        hoverBg: 'bg-pink-50 dark:bg-pink-900/20'
      },
      { 
        id: 'ranks', 
        label: 'Ranks', 
        path: '/dashboard/ranks', 
        icon: (
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
          </svg>
        ),
        bgColor: 'bg-yellow-500',
        textColor: 'text-yellow-700 dark:text-yellow-400',
        hoverBg: 'bg-yellow-50 dark:bg-yellow-900/20'
      }
    ] : [])
  ];

  // Check for mobile screen size
  useEffect(() => {
    const checkScreenSize = () => {
      const wasMobile = isMobile;
      const nowMobile = window.innerWidth < 768;
      setIsMobile(nowMobile);
      
      // Reset manual collapse state when switching between mobile/desktop
      if (wasMobile !== nowMobile) {
        setUserManuallyCollapsed(false);
        setIsHoveringSidebar(false);
      }
    };

    checkScreenSize();
    window.addEventListener('resize', checkScreenSize);
    return () => window.removeEventListener('resize', checkScreenSize);
  }, [isMobile]);

  // Persist sidebar collapse state - only run once on mount
  useEffect(() => {
    const savedCollapseState = localStorage.getItem('sidebarCollapsed');
    if (savedCollapseState !== null && onToggleCollapse) {
      const isCollapsedSaved = JSON.parse(savedCollapseState);
      if (isCollapsedSaved !== isCollapsed) {
        onToggleCollapse();
      }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []); // Only run once on mount

  useEffect(() => {
    if (typeof isCollapsed === 'boolean') {
      localStorage.setItem('sidebarCollapsed', JSON.stringify(isCollapsed));
    }
  }, [isCollapsed]);

  const handleNavigation = (item) => {
    // Persist the active section to localStorage
    localStorage.setItem('dashboardActiveSection', item.id);
    
    onNavigate(item.id);
    navigate(item.path);
    
    // On mobile, always collapse sidebar after navigation
    if (isMobile && onToggleCollapse && !isCollapsed) {
      // Clear the expansion flag since we're auto-collapsing after navigation
      localStorage.removeItem('userExpandedSidebar');
      onToggleCollapse();
    }
  };

  const handleToggleCollapse = () => {
    setUserManuallyCollapsed(!isCollapsed);
    setIsHoveringSidebar(false); // Reset hover state immediately
    onToggleCollapse();
  };

  const isActive = (itemId) => {
    return location.pathname.includes(itemId) || activeSection === itemId;
  };

  // Dynamic width based on collapsed state and hover (but not on mobile)
  // For mobile: show expanded only when not collapsed
  // For desktop: show expanded when not collapsed OR when collapsed but hovering (and not manually collapsed)
  const shouldShowExpanded = isMobile 
    ? !isCollapsed 
    : (!isCollapsed || (isCollapsed && isHoveringSidebar && !userManuallyCollapsed));
  const sidebarWidth = shouldShowExpanded ? 'w-64' : 'w-20';
  // Make sidebar transparent on mobile only
  const sidebarClass = `fixed left-0 top-0 h-full ${sidebarWidth} ${
    isMobile 
      ? 'bg-slate-900/80 backdrop-blur-sm shadow-xl border-r border-slate-700/50' 
      : 'bg-slate-900 dark:bg-slate-900 shadow-xl border-r border-slate-700 dark:border-slate-700'
  } z-20 transition-all duration-300 ease-in-out`;

  // Mobile overlay when sidebar is open
  const showOverlay = isMobile && !isCollapsed;

  // Handle mouse events only on desktop
  const handleMouseEnter = () => {
    if (!isMobile && !userManuallyCollapsed) {
      setIsHoveringSidebar(true);
    }
  };

  const handleMouseLeave = () => {
    if (!isMobile) {
      setIsHoveringSidebar(false);
    }
  };

  return (
    <>
      {/* Mobile overlay */}
      {showOverlay && (
        <div 
          className="fixed inset-0 bg-black/50 backdrop-blur-sm z-10 md:hidden"
          onClick={handleToggleCollapse}
        />
      )}
      
      {/* Mobile-only transparent header with hamburger menu */}
      {isMobile && isCollapsed && (
        <div className="fixed top-0 left-0 right-0 z-30 h-16 bg-slate-900/20 backdrop-blur-sm border-b border-slate-700/30">
          <div className="flex items-center h-full px-4">
            <button
              onClick={handleToggleCollapse}
              className="p-3 rounded-lg bg-slate-900/60 backdrop-blur-sm shadow-lg hover:bg-slate-800/70 transition-all duration-200 touch-manipulation"
              aria-label="Open menu"
            >
              <div className="w-5 h-5 flex flex-col justify-center items-center space-y-1">
                <div className="w-4 h-0.5 bg-white"></div>
                <div className="w-4 h-0.5 bg-white"></div>
                <div className="w-4 h-0.5 bg-white"></div>
              </div>
            </button>
          </div>
        </div>
      )}
      
      {/* Sidebar - only show on desktop or when expanded on mobile */}
      {(!isMobile || !isCollapsed) && (
        <div 
          className={sidebarClass}
          onMouseEnter={handleMouseEnter}
          onMouseLeave={handleMouseLeave}
        >
          <div className={`p-4 ${!shouldShowExpanded ? 'px-2' : ''}`}>
            {/* Header with toggle button */}
            <div className={`flex items-center justify-between mb-8 ${!shouldShowExpanded ? 'flex-col space-y-4' : ''}`}>
              {shouldShowExpanded && (
                <h2 className="text-xl font-bold text-white truncate">Developer Dashboard</h2>
              )}
              <button
                onClick={handleToggleCollapse}
                className={`p-2 rounded-lg hover:bg-slate-800 transition-colors duration-200 touch-manipulation ${
                  !shouldShowExpanded 
                    ? 'w-12 h-12 flex items-center justify-center bg-slate-800/50' 
                    : ''
                } ${isMobile ? 'bg-slate-800/70 hover:bg-slate-700' : ''}`}
                aria-label={isCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
              >
                {isMobile ? (
                  // X icon for mobile when expanded
                  <div className="w-5 h-5 flex flex-col justify-center items-center">
                    <div className="w-4 h-0.5 bg-white rotate-45 translate-y-0.5"></div>
                    <div className="w-4 h-0.5 bg-white -rotate-45 -translate-y-0.5"></div>
                  </div>
                ) : (
                  // Arrow for desktop
                  <span className="text-slate-400 select-none">
                    {isCollapsed ? '→' : '←'}
                  </span>
                )}
              </button>
            </div>
            
            {/* Navigation */}
            <nav className={`${shouldShowExpanded ? 'space-y-3' : 'space-y-4'}`}>
              {navigationItems.map((item) => (
                <div key={item.id} className="relative group">
                  <button
                    onClick={() => handleNavigation(item)}
                    className={`w-full flex items-center justify-center transition-all duration-300 relative overflow-hidden touch-manipulation ${
                      shouldShowExpanded ? 'px-4 py-3 rounded-lg' : 'p-0'
                    } ${
                      isActive(item.id)
                        ? `${shouldShowExpanded ? 'bg-slate-800 text-blue-400' : ''}`
                        : `text-slate-400 hover:text-white ${shouldShowExpanded ? 'hover:bg-slate-800' : ''}`
                    }`}
                  >
                    {/* Icon container - always square */}
                    <div className={`flex items-center justify-center transition-all duration-300 ${
                      shouldShowExpanded 
                        ? 'w-6 h-6 mr-3 flex-shrink-0' 
                        : 'w-12 h-12 rounded-lg hover:bg-slate-800'
                    } ${
                      isActive(item.id) && !shouldShowExpanded 
                        ? 'bg-blue-600 text-white' 
                        : ''
                    }`}>
                      <div className="w-5 h-5">
                        {item.icon}
                      </div>
                    </div>
                    
                    {/* Label - show when expanded */}
                    {shouldShowExpanded && (
                      <span className="truncate transition-all duration-300 flex-1 text-left select-none">
                        {item.label}
                      </span>
                    )}
                  </button>
                </div>
              ))}
            </nav>

            {/* Logout Button - Fixed at bottom */}
            <div className={`absolute bottom-4 left-0 right-0 ${shouldShowExpanded ? 'px-4' : 'px-2'}`}>
              <button
                onClick={() => {
                  // Clear any stored user data
                  localStorage.removeItem('github_username');
                  localStorage.removeItem('v3_scan_data');
                  localStorage.removeItem('dashboardActiveSection');
                  localStorage.removeItem('sidebarCollapsed');
                  
                  // Redirect to scan page
                  navigate('/');
                }}
                className={`w-full flex items-center justify-center transition-all duration-300 relative overflow-hidden touch-manipulation border border-red-600/30 hover:border-red-500 ${
                  shouldShowExpanded ? 'px-4 py-3 rounded-lg' : 'p-0'
                } text-red-400 hover:text-red-300 hover:bg-red-900/20`}
              >
                {/* Icon container */}
                <div className={`flex items-center justify-center transition-all duration-300 ${
                  shouldShowExpanded 
                    ? 'w-6 h-6 mr-3 flex-shrink-0' 
                    : 'w-12 h-12 rounded-lg hover:bg-red-900/30'
                }`}>
                  <div className="w-5 h-5">
                    <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                    </svg>
                  </div>
                </div>
                
                {/* Label - show when expanded */}
                {shouldShowExpanded && (
                  <span className="truncate transition-all duration-300 flex-1 text-left select-none font-medium">
                    Logout
                  </span>
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
};

export default Sidebar;