/**
 * Profile Service
 * Handles API calls for user profile management
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class ProfileService {
  /**
   * Update user profile
   * @param {string} username - GitHub username
   * @param {Object} profileData - Profile data to update
   * @returns {Promise<Object>} Update result
   */
  async updateProfile(username, profileData) {
    try {
      // Map frontend form fields to backend expected fields
      const backendData = {
        full_name: profileData.fullName,
        university: profileData.university,
        district: profileData.cityDistrict,
        mobile_number: profileData.mobileNumber,
        bio: profileData.bio, // Proper bio field mapping
        company: profileData.company, // Proper company field mapping
        work_status: this.mapAvailabilityToWorkStatus(profileData.availability),
        links: {
          email: profileData.email,
          ...profileData.socialLinks
        }
      };

      const response = await fetch(`${API_BASE_URL}/api/v3/database/profile/${username}/complete`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(backendData),
      });

      if (!response.ok) {
        if (response.status === 404) {
          throw new Error('User not found');
        }
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Error updating profile:', error);
      throw error;
    }
  }

  /**
   * Get user profile
   * @param {string} username - GitHub username
   * @returns {Promise<Object>} User profile data
   */
  async getProfile(username) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v3/database/profile/${username}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        if (response.status === 404) {
          throw new Error('User not found');
        }
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      // Map backend fields to frontend form fields
      return this.mapBackendToFrontend(data.profile);
    } catch (error) {
      console.error('Error fetching profile:', error);
      throw error;
    }
  }

  /**
   * Map frontend availability to backend work_status
   * @param {string} availability - Frontend availability value
   * @returns {string} Backend work_status value
   */
  mapAvailabilityToWorkStatus(availability) {
    const mapping = {
      'ready_to_work': 'ready_to_work',
      'open_to_offers': 'ready_to_work', // Map to ready_to_work for now
      'unavailable': 'not_available'
    };
    return mapping[availability] || 'not_available';
  }

  /**
   * Map backend profile data to frontend form structure
   * @param {Object} backendData - Backend profile data
   * @returns {Object} Frontend form data
   */
  mapBackendToFrontend(backendData) {
    const links = backendData.links || {};
    
    return {
      fullName: backendData.full_name || '',
      mobileNumber: backendData.mobile_number || '',
      bio: backendData.bio || '', // Proper bio field mapping
      company: backendData.company || '', // Proper company field mapping
      cityDistrict: backendData.district || '',
      university: backendData.university || '',
      email: links.email || backendData.email || '',
      availability: this.mapWorkStatusToAvailability(backendData.work_status),
      socialLinks: {
        linkedin: links.linkedin || '',
        github: links.github || '',
        leetcode: links.leetcode || '',
        medium: links.medium || '',
        reddit: links.reddit || '',
        stackoverflow: links.stackoverflow || ''
      }
    };
  }

  /**
   * Map backend work_status to frontend availability
   * @param {string} workStatus - Backend work_status value
   * @returns {string} Frontend availability value
   */
  mapWorkStatusToAvailability(workStatus) {
    const mapping = {
      'ready_to_work': 'ready_to_work',
      'work_after_graduation': 'open_to_offers',
      'not_available': 'unavailable'
    };
    return mapping[workStatus] || '';
  }
}

export default new ProfileService();