import { useState, useEffect, useMemo, lazy, Suspense } from 'react';
import { Routes, Route, Navigate, useLocation } from 'react-router-dom';
import Sidebar from '../components/dashboard/Sidebar';
import OverviewPage from '../components/dashboard/OverviewPage';
import ErrorBoundary from '../components/dashboard/ErrorBoundary';
import LoadingState from '../components/dashboard/LoadingState';

// Lazy load secondary pages for better performance
const LanguagePage = lazy(() => import('../components/dashboard/LanguagePage'));
const RepositoryInsights = lazy(() => import('../components/dashboard/RepositoryInsights'));
const ProfilePage = lazy(() => import('../components/dashboard/ProfilePage'));
const RanksPage = lazy(() => import('../components/dashboard/RanksPage'));

const DeveloperDashboard = () => {
  const location = useLocation();
  
  // Get scan data from location state to determine if user is external
  const scanData = location.state?.scanData;
  const isExternalUser = scanData?.scan_type === "external";
  
  const [activeSection, setActiveSection] = useState(() => {
    // Initialize with saved section or derive from current path or default to 'overview'
    const saved = localStorage.getItem('dashboardActiveSection');
    if (saved) return saved;
    
    // Derive from current path
    const pathSegments = location.pathname.split('/');
    const currentSection = pathSegments[pathSegments.length - 1];
    const validSections = ['overview', 'language', 'repo', 'profile', 'ranks'];
    
    return validSections.includes(currentSection) ? currentSection : 'overview';
  });

  const [sidebarCollapsed, setSidebarCollapsed] = useState(() => {
    // Initialize sidebar collapse state from localStorage
    const saved = localStorage.getItem('sidebarCollapsed');
    return saved ? JSON.parse(saved) : false;
  });

  const [isMobile, setIsMobile] = useState(false);

  // Apply dark mode to document (force dark mode)
  useEffect(() => {
    document.documentElement.classList.add('dark');
  }, []);

  // Performance optimization: Debounce resize events
  useEffect(() => {
    let timeoutId;
    const debouncedCheckScreenSize = () => {
      clearTimeout(timeoutId);
      timeoutId = setTimeout(() => {
        const width = window.innerWidth;
        const mobile = width < 768;
        const tablet = width >= 768 && width < 1024;
        const desktop = width >= 1024;
        
        setIsMobile(mobile);
        
        // Auto-collapse sidebar on mobile and tablet by default (but not if user just manually expanded it)
        if ((mobile || tablet) && !sidebarCollapsed && !localStorage.getItem('userExpandedSidebar')) {
          setSidebarCollapsed(true);
        }
        
        // Auto-expand sidebar on desktop if user hasn't manually collapsed it
        if (desktop && sidebarCollapsed && !localStorage.getItem('userCollapsedSidebar')) {
          setSidebarCollapsed(false);
        }
      }, 150); // 150ms debounce
    };

    debouncedCheckScreenSize();
    window.addEventListener('resize', debouncedCheckScreenSize);
    return () => {
      clearTimeout(timeoutId);
      window.removeEventListener('resize', debouncedCheckScreenSize);
    };
  }, [sidebarCollapsed]);

  // Update active section when route changes
  useEffect(() => {
    const pathSegments = location.pathname.split('/');
    const currentSection = pathSegments[pathSegments.length - 1];
    const validSections = ['overview', 'language', 'repo', 'profile', 'ranks'];
    
    if (validSections.includes(currentSection) && currentSection !== activeSection) {
      // Use a microtask to avoid setState in effect
      queueMicrotask(() => {
        setActiveSection(currentSection);
        localStorage.setItem('dashboardActiveSection', currentSection);
      });
    }
  }, [location.pathname, activeSection]);

  // Save active section to localStorage whenever it changes
  useEffect(() => {
    localStorage.setItem('dashboardActiveSection', activeSection);
  }, [activeSection]);

  const handleNavigate = (section) => {
    setActiveSection(section);
  };

  // Optimized sidebar toggle with user preference tracking
  const handleToggleCollapse = () => {
    setSidebarCollapsed(prev => {
      const newState = !prev;
      // Batch localStorage updates
      requestAnimationFrame(() => {
        if (newState) {
          localStorage.setItem('userCollapsedSidebar', 'true');
          localStorage.removeItem('userExpandedSidebar'); // Clear expansion flag when collapsing
        } else {
          localStorage.removeItem('userCollapsedSidebar');
          // Set expansion flag when expanding on mobile to prevent auto-collapse
          if (isMobile) {
            localStorage.setItem('userExpandedSidebar', 'true');
          }
        }
        localStorage.setItem('sidebarCollapsed', JSON.stringify(newState));
      });
      return newState;
    });
  };

  // Memoize theme and responsive calculations for performance
  const themeClasses = useMemo(() => ({
    background: 'min-h-screen bg-gray-50 dark:bg-n-8 flex relative',
    decorativeGrid: 'absolute inset-0 bg-[linear-gradient(rgba(0,0,0,0.02)_1px,transparent_1px),linear-gradient(90deg,rgba(0,0,0,0.02)_1px,transparent_1px)] dark:bg-[linear-gradient(rgba(255,255,255,0.02)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.02)_1px,transparent_1px)] bg-[size:50px_50px]',
    gradientOrb1: 'absolute top-1/4 left-1/4 w-96 h-96 bg-gradient-to-r from-blue-100/30 to-purple-100/30 dark:from-color-1/10 dark:to-color-2/10 rounded-full blur-3xl',
    gradientOrb2: 'absolute bottom-1/4 right-1/4 w-96 h-96 bg-gradient-to-r from-purple-100/30 to-pink-100/30 dark:from-color-3/10 dark:to-color-4/10 rounded-full blur-3xl'
  }), []);

  // Memoize main content classes for performance
  const mainContentClass = useMemo(() => {
    const baseClasses = 'flex-1 transition-all duration-300 ease-in-out';
    
    if (isMobile) {
      // Add top padding for mobile header when sidebar is collapsed
      const topPadding = sidebarCollapsed ? 'pt-20' : 'pt-4';
      return `${baseClasses} px-4 py-4 ${topPadding}`;
    }
    
    const marginClass = sidebarCollapsed ? 'ml-20' : 'ml-64';
    return `${baseClasses} ${marginClass} px-6 py-6 lg:px-8 lg:py-8`;
  }, [isMobile, sidebarCollapsed]);

  // Error handler for dashboard-level errors
  const handleDashboardError = (error, errorInfo) => {
    console.error('Dashboard Error:', error, errorInfo);
    // Could send to error reporting service here
  };

  return (
    <ErrorBoundary
      title="Dashboard Error"
      message="The dashboard encountered an unexpected error. Please refresh the page to try again."
      onError={handleDashboardError}
      showDetails={import.meta.env.DEV}
    >
      <div className={themeClasses.background}>
        {/* Background decorative elements */}
        <div className="absolute inset-0 overflow-hidden pointer-events-none">
          {/* Subtle grid pattern */}
          <div className={themeClasses.decorativeGrid} />
          
          {/* Gradient orbs */}
          <div className={themeClasses.gradientOrb1} />
          <div className={themeClasses.gradientOrb2} />
        </div>



        {/* Sidebar Navigation */}
        <ErrorBoundary
          title="Navigation Error"
          message="The navigation sidebar encountered an error."
          showRetry={true}
        >
          <Sidebar 
            activeSection={activeSection} 
            onNavigate={handleNavigate}
            isCollapsed={sidebarCollapsed}
            onToggleCollapse={handleToggleCollapse}
            isExternalUser={isExternalUser}
          />
        </ErrorBoundary>
        
        {/* Main Content Area */}
        <div className={`${mainContentClass} transition-all duration-300 ease-in-out relative z-10`}>
          <ErrorBoundary
            title="Page Content Error"
            message="The page content failed to load. Please try refreshing or navigating to a different section."
            showRetry={true}
          >
            <Suspense fallback={<LoadingState message="Loading page..." />}>
              <Routes>
                <Route path="/" element={<Navigate to="/dashboard/overview" replace />} />
                <Route path="/overview" element={<OverviewPage />} />
                <Route path="/language" element={<LanguagePage />} />
                <Route 
                  path="/repo" 
                  element={
                    isExternalUser ? (
                      <Navigate to="/dashboard/overview" replace />
                    ) : (
                      <RepositoryInsights />
                    )
                  } 
                />
                <Route 
                  path="/profile" 
                  element={
                    isExternalUser ? (
                      <Navigate to="/dashboard/overview" replace />
                    ) : (
                      <ProfilePage />
                    )
                  } 
                />
                <Route 
                  path="/ranks" 
                  element={
                    isExternalUser ? (
                      <Navigate to="/dashboard/overview" replace />
                    ) : (
                      <RanksPage />
                    )
                  } 
                />
              </Routes>
            </Suspense>
          </ErrorBoundary>
        </div>
      </div>
    </ErrorBoundary>
  );
};

export default DeveloperDashboard;