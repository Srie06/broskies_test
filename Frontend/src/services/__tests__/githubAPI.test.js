import { describe, it, expect, vi, beforeEach } from 'vitest';
import { githubAPI } from '../githubAPI.js';

// Mock axios
vi.mock('axios', () => ({
  default: {
    create: vi.fn(() => ({
      get: vi.fn(),
      post: vi.fn(),
    })),
  },
}));

describe('GitHub API Service', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('getUserInfo', () => {
    it('should fetch and format user information correctly', async () => {
      const mockResponse = {
        data: {
          login: 'testuser',
          name: 'Test User',
          avatar_url: 'https://github.com/avatar.jpg',
          bio: 'Test bio',
          location: 'Test City',
          company: 'Test Company',
          blog: 'https://testblog.com',
          public_repos: 42,
          followers: 100,
          following: 50,
          created_at: '2020-01-01T00:00:00Z',
          updated_at: '2024-01-01T00:00:00Z'
        }
      };

      // Mock the axios instance
      const mockAxiosInstance = {
        get: vi.fn().mockResolvedValue(mockResponse)
      };
      
      // Mock axios.create to return our mock instance
      const axios = await import('axios');
      axios.default.create.mockReturnValue(mockAxiosInstance);

      const result = await githubAPI.getUserInfo('testuser');

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/users/testuser');
      expect(result).toEqual({
        githubUsername: 'testuser',
        name: 'Test User',
        avatarUrl: 'https://github.com/avatar.jpg',
        bio: 'Test bio',
        location: 'Test City',
        company: 'Test Company',
        blog: 'https://testblog.com',
        publicRepos: 42,
        followers: 100,
        following: 50,
        createdAt: '2020-01-01T00:00:00Z',
        updatedAt: '2024-01-01T00:00:00Z'
      });
    });

    it('should handle API errors gracefully', async () => {
      const mockAxiosInstance = {
        get: vi.fn().mockRejectedValue(new Error('API Error'))
      };
      
      const axios = await import('axios');
      axios.default.create.mockReturnValue(mockAxiosInstance);

      await expect(githubAPI.getUserInfo('nonexistent')).rejects.toThrow('Failed to fetch user information for nonexistent');
    });
  });

  describe('getUserRepositories', () => {
    it('should fetch user repositories with correct parameters', async () => {
      const mockResponse = {
        data: [
          {
            name: 'test-repo',
            full_name: 'testuser/test-repo',
            description: 'Test repository',
            language: 'JavaScript',
            stargazers_count: 10,
            forks_count: 5,
            updated_at: '2024-01-01T00:00:00Z'
          }
        ]
      };

      const mockAxiosInstance = {
        get: vi.fn().mockResolvedValue(mockResponse)
      };
      
      const axios = await import('axios');
      axios.default.create.mockReturnValue(mockAxiosInstance);

      const result = await githubAPI.getUserRepositories('testuser');

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/users/testuser/repos', {
        params: {
          type: 'public',
          sort: 'updated',
          direction: 'desc',
          page: 1,
          per_page: 100
        }
      });
      expect(result).toEqual(mockResponse.data);
    });
  });
});