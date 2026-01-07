/**
 * User Context Provider
 * Manages user authentication state and data across the application
 */

import { createContext, useContext, useState, useEffect } from 'react';
import languageService from '../services/languageService';

const UserContext = createContext();

export const useUser = () => {
  const context = useContext(UserContext);
  if (!context) {
    throw new Error('useUser must be used within a UserProvider');
  }
  return context;
};

export const UserProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  // Initialize user state on mount
  useEffect(() => {
    const initializeUser = async () => {
      try {
        setIsLoading(true);
        
        // Get current user from various sources
        const username = languageService.getCurrentUser();
        
        if (username) {
          // Check if we have additional user data stored
          const storedUserData = localStorage.getItem('currentUser');
          let userData = { username };
          
          if (storedUserData) {
            try {
              const parsed = JSON.parse(storedUserData);
              userData = { ...userData, ...parsed };
            } catch (e) {
              // If parsing fails, just use the username
            }
          }
          
          // Check if we have V3 scan data
          const v3ScanData = localStorage.getItem('v3_scan_data');
          if (v3ScanData) {
            try {
              const scanData = JSON.parse(v3ScanData);
              userData.scanData = scanData;
              userData.hasV3Data = true;
            } catch (e) {
              console.warn('Failed to parse V3 scan data:', e);
            }
          }
          
          // Check if we have GitHub token
          const githubToken = localStorage.getItem('github_token');
          if (githubToken) {
            userData.hasToken = true;
            setIsAuthenticated(true);
          }
          
          setUser(userData);
        }
      } catch (error) {
        console.error('Failed to initialize user:', error);
      } finally {
        setIsLoading(false);
      }
    };

    initializeUser();
  }, []);

  // Listen for storage changes (for cross-tab synchronization)
  useEffect(() => {
    const handleStorageChange = (e) => {
      if (e.key === 'github_username' || e.key === 'currentUser' || e.key === 'v3_scan_data') {
        // Re-initialize user when storage changes
        const username = languageService.getCurrentUser();
        if (username !== user?.username) {
          window.location.reload(); // Simple approach - reload to reinitialize
        }
      }
    };

    window.addEventListener('storage', handleStorageChange);
    return () => window.removeEventListener('storage', handleStorageChange);
  }, [user]);

  const login = async (userData) => {
    try {
      // Store user data
      localStorage.setItem('github_username', userData.username || userData.login);
      localStorage.setItem('currentUser', JSON.stringify(userData));
      
      if (userData.token) {
        localStorage.setItem('github_token', userData.token);
        setIsAuthenticated(true);
      }
      
      setUser({
        username: userData.username || userData.login,
        ...userData
      });
      
      return true;
    } catch (error) {
      console.error('Login failed:', error);
      return false;
    }
  };

  const logout = () => {
    languageService.clearCurrentUser();
    setUser(null);
    setIsAuthenticated(false);
  };

  const updateUser = (updates) => {
    if (user) {
      const updatedUser = { ...user, ...updates };
      setUser(updatedUser);
      
      // Update localStorage
      localStorage.setItem('currentUser', JSON.stringify(updatedUser));
      if (updatedUser.username) {
        localStorage.setItem('github_username', updatedUser.username);
      }
      
      return Promise.resolve(updatedUser);
    }
    return Promise.reject(new Error('No user to update'));
  };

  const refreshUser = async () => {
    const githubToken = localStorage.getItem('github_token');
    if (githubToken && user?.username) {
      try {
        const username = await languageService.fetchUserFromToken(githubToken);
        if (username) {
          // Re-initialize user data
          const storedUserData = localStorage.getItem('currentUser');
          if (storedUserData) {
            const userData = JSON.parse(storedUserData);
            setUser({ ...user, ...userData });
          }
        }
      } catch (error) {
        console.error('Failed to refresh user:', error);
      }
    }
  };

  const value = {
    user,
    isLoading,
    isAuthenticated,
    login,
    logout,
    updateUser,
    refreshUser,
    // Helper methods
    getUsername: () => user?.username || null,
    hasV3Data: () => user?.hasV3Data || false,
    getScanData: () => user?.scanData || null,
  };

  return (
    <UserContext.Provider value={value}>
      {children}
    </UserContext.Provider>
  );
};

export default UserContext;