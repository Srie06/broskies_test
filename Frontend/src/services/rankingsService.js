/**
 * Rankings Service for BroskiesHub V3
 * Handles API calls for global, university, and regional rankings
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || import.meta.env.VITE_API_URL || 'http://localhost:8000';

class RankingsService {
  /**
   * Get global rankings
   */
  async getGlobalRankings(limit = 50, offset = 0) {
    try {
      console.log('🔍 Fetching global rankings from:', `${API_BASE_URL}/api/rankings/global?limit=${limit}&offset=${offset}`);
      
      const response = await fetch(
        `${API_BASE_URL}/api/rankings/global?limit=${limit}&offset=${offset}`,
        {
          method: 'GET',
          headers: {
            'Content-Type': 'application/json',
          },
        }
      );

      console.log('📡 Global rankings response status:', response.status);

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      console.log('✅ Global rankings data received:', data);
      return data;
    } catch (error) {
      console.error('❌ Error fetching global rankings:', error);
      throw error;
    }
  }

  /**
   * Get university rankings
   */
  async getUniversityRankings(university = null, limit = 50, offset = 0) {
    try {
      let url = `${API_BASE_URL}/api/rankings/university?limit=${limit}&offset=${offset}`;
      if (university) {
        url += `&university=${encodeURIComponent(university)}`;
      }

      console.log('🔍 Fetching university rankings from:', url);

      const response = await fetch(url, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      console.log('📡 University rankings response status:', response.status);

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      console.log('✅ University rankings data received:', data);
      return data;
    } catch (error) {
      console.error('❌ Error fetching university rankings:', error);
      throw error;
    }
  }

  /**
   * Get regional/district rankings
   */
  async getRegionalRankings(district = null, limit = 50, offset = 0) {
    try {
      let url = `${API_BASE_URL}/api/rankings/regional?limit=${limit}&offset=${offset}`;
      if (district) {
        url += `&district=${encodeURIComponent(district)}`;
      }

      console.log('🔍 Fetching regional rankings from:', url);

      const response = await fetch(url, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      console.log('📡 Regional rankings response status:', response.status);

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      console.log('✅ Regional rankings data received:', data);
      return data;
    } catch (error) {
      console.error('❌ Error fetching regional rankings:', error);
      throw error;
    }
  }

  /**
   * Get list of all universities
   */
  async getUniversitiesList() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/rankings/universities`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error fetching universities list:', error);
      throw error;
    }
  }

  /**
   * Get list of all districts
   */
  async getDistrictsList() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/rankings/districts`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error fetching districts list:', error);
      throw error;
    }
  }

  /**
   * Get specific user's rankings across all categories
   */
  async getUserRankings(username) {
    try {
      const response = await fetch(
        `${API_BASE_URL}/api/rankings/user/${encodeURIComponent(username)}`,
        {
          method: 'GET',
          headers: {
            'Content-Type': 'application/json',
          },
        }
      );

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error fetching user rankings:', error);
      throw error;
    }
  }

  /**
   * Get ranking statistics
   */
  async getRankingStats() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/rankings/stats`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error fetching ranking stats:', error);
      throw error;
    }
  }

  /**
   * Transform API data to match frontend component format
   */
  transformRankingData(apiData, currentUser = null) {
    if (!apiData || !apiData.rankings) {
      return [];
    }

    return apiData.rankings.map(user => ({
      id: user.rank,
      rank: user.rank,
      name: user.name,
      avatar: user.avatar,
      score: Math.round(user.score),
      githubStreak: user.github_streak,
      isCurrentUser: currentUser ? user.username === currentUser : false,
      username: user.username,
      location: user.location,
      university: user.university,
      district: user.district,
      primaryLanguage: user.primary_language,
      totalStars: user.total_stars,
      totalCommits: user.total_commits
    }));
  }

  /**
   * Get mock data as fallback
   */
  getMockGlobalData() {
    return [
      { id: 1, rank: 1, name: "Global Master", avatar: "GM", score: 9950, githubStreak: 120, isCurrentUser: false },
      { id: 2, rank: 2, name: "World Coder", avatar: "WC", score: 9800, githubStreak: 115, isCurrentUser: false },
      { id: 3, rank: 3, name: "Planet Dev", avatar: "PD", score: 9650, githubStreak: 110, isCurrentUser: false },
      { id: 4, rank: 4, name: "Universal Pro", avatar: "UP", score: 9400, githubStreak: 105, isCurrentUser: false },
      { id: 5, rank: 5, name: "International", avatar: "IN", score: 9200, githubStreak: 100, isCurrentUser: false },
      { id: 6, rank: 6, name: "Continental", avatar: "CO", score: 8950, githubStreak: 95, isCurrentUser: false },
      { id: 7, rank: 7, name: "Worldwide", avatar: "WW", score: 8700, githubStreak: 90, isCurrentUser: false },
      { id: 8, rank: 8, name: "Global Elite", avatar: "GE", score: 8450, githubStreak: 85, isCurrentUser: false },
      { id: 9, rank: 9, name: "You", avatar: "ME", score: 8200, githubStreak: 80, isCurrentUser: true },
      { id: 10, rank: 10, name: "Earth Coder", avatar: "EC", score: 7950, githubStreak: 75, isCurrentUser: false },
    ];
  }

  getMockDistrictData() {
    return [
      { id: 1, rank: 1, name: "Sarah Johnson", avatar: "SJ", score: 9850, githubStreak: 89, isCurrentUser: false },
      { id: 2, rank: 2, name: "Mike Chen", avatar: "MC", score: 9520, githubStreak: 82, isCurrentUser: false },
      { id: 3, rank: 3, name: "Emma Davis", avatar: "ED", score: 9200, githubStreak: 78, isCurrentUser: false },
      { id: 4, rank: 4, name: "James Wilson", avatar: "JW", score: 8950, githubStreak: 75, isCurrentUser: false },
      { id: 5, rank: 5, name: "Lisa Anderson", avatar: "LA", score: 8675, githubStreak: 68, isCurrentUser: false },
      { id: 6, rank: 6, name: "Tom Martinez", avatar: "TM", score: 8450, githubStreak: 65, isCurrentUser: false },
      { id: 7, rank: 7, name: "Nina Patel", avatar: "NP", score: 8120, githubStreak: 62, isCurrentUser: false },
      { id: 8, rank: 8, name: "David Lee", avatar: "DL", score: 7980, githubStreak: 58, isCurrentUser: false },
      { id: 9, rank: 9, name: "Sophie Brown", avatar: "SB", score: 7750, githubStreak: 55, isCurrentUser: false },
      { id: 10, rank: 10, name: "Alex Turner", avatar: "AT", score: 7520, githubStreak: 51, isCurrentUser: false },
      { id: 11, rank: 11, name: "Rachel Green", avatar: "RG", score: 7280, githubStreak: 48, isCurrentUser: false },
      { id: 12, rank: 12, name: "You", avatar: "ME", score: 7050, githubStreak: 45, isCurrentUser: true },
    ];
  }

  getMockInstitutionData() {
    return [
      { id: 1, rank: 1, name: "Anna Williams", avatar: "AW", score: 8920, githubStreak: 95, isCurrentUser: false },
      { id: 2, rank: 2, name: "Chris Evans", avatar: "CE", score: 8650, githubStreak: 88, isCurrentUser: false },
      { id: 3, rank: 3, name: "Maya Patel", avatar: "MP", score: 8200, githubStreak: 81, isCurrentUser: false },
      { id: 4, rank: 4, name: "John Smith", avatar: "JS", score: 7890, githubStreak: 76, isCurrentUser: false },
      { id: 5, rank: 5, name: "You", avatar: "ME", score: 7550, githubStreak: 72, isCurrentUser: true },
      { id: 6, rank: 6, name: "Emily Clark", avatar: "EC", score: 7320, githubStreak: 68, isCurrentUser: false },
      { id: 7, rank: 7, name: "Ryan Cooper", avatar: "RC", score: 7100, githubStreak: 64, isCurrentUser: false },
      { id: 8, rank: 8, name: "Olivia Taylor", avatar: "OT", score: 6850, githubStreak: 59, isCurrentUser: false },
    ];
  }
}

// Export singleton instance
const rankingsService = new RankingsService();
export default rankingsService;