#!/usr/bin/env python3
"""
Integration Tests for Complete Workflows - Task 9.3
Tests end-to-end workflows for BroskiesHub V3 PostgreSQL integration
"""

import pytest
import asyncio
import json
import time
import threading
from datetime import datetime, timedelta
from typing import Dict, Any, List
import logging

# Test configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TestIntegrationWorkflows:
    """Integration tests for complete database workflows"""
    
    @pytest.fixture(autouse=True)
    def setup_test_environment(self):
        """Set up test environment before each test"""
        try:
            from database.services.database_service import get_db_service, get_cached_db_service
            from database.cache.redis_cache import get_redis_cache
            
            self.db_service = get_db_service()
            self.cached_db_service = get_cached_db_service()
            self.cache = get_redis_cache()
            
            # Clear test data before each test
            self._cleanup_test_data()
            
            yield
            
            # Cleanup after test
            self._cleanup_test_data()
            
        except Exception as e:
            logger.warning(f"Test setup failed: {str(e)}. Some tests may be skipped.")
            pytest.skip(f"Test environment setup failed: {str(e)}")
    
    def _cleanup_test_data(self):
        """Clean up test data from database and cache"""
        try:
            # Clean up test users
            test_usernames = [
                'test_integration_user_1',
                'test_integration_user_2', 
                'test_concurrent_user_1',
                'test_concurrent_user_2',
                'test_workflow_user'
            ]
            
            with self.db_service.SessionLocal() as session:
                from database.models.user_profile import UserProfile
                
                for username in test_usernames:
                    user = session.query(UserProfile).filter_by(github_username=username).first()
                    if user:
                        session.delete(user)
                
                session.commit()
            
            # Clear cache
            if self.cache and self.cache.redis_client:
                for username in test_usernames:
                    self.cache.invalidate_user_cache(username)
                self.cache.invalidate_leaderboard_cache()
            
        except Exception as e:
            logger.warning(f"Cleanup failed: {str(e)}")
    
    def _create_test_analysis_data(self, username: str, score: float = 85.5) -> Dict[str, Any]:
        """Create test V3 analysis data"""
        return {
            'username': username,
            'overall_score': score,
            'primary_language': 'Python',
            'total_repositories': 25,
            'public_repositories': 20,
            'followers': 150,
            'following': 75,
            'total_stars': 500,
            'total_forks': 120,
            'contribution_years': 3,
            'languages': [
                {'name': 'Python', 'count': 15, 'percentage': 60.0, 'total_lines': 50000, 'used_in_repo_count': 15},
                {'name': 'JavaScript', 'count': 8, 'percentage': 32.0, 'total_lines': 25000, 'used_in_repo_count': 8},
                {'name': 'TypeScript', 'count': 2, 'percentage': 8.0, 'total_lines': 5000, 'used_in_repo_count': 2}
            ],
            'repositories': [
                {
                    'name': 'awesome-project',
                    'description': 'An awesome test project',
                    'languages_used': ['Python', 'JavaScript'],
                    'stars': 250,
                    'forks': 50,
                    'importance_score': 95.0,
                    'complexity_analysis': {'complexity_score': 8.5, 'maintainability': 'high'}
                }
            ],
            'code_metrics': {
                'total_lines': 80000,
                'total_files': 500,
                'complexity_score': 7.8,
                'documentation_ratio': 0.85,
                'test_coverage': 0.92
            },
            'github_profile': {
                'contributions': 1250,
                'longest_streak': 45
            },
            'importance_category': 'significant',
            'scan_completed': True,
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat()
        }
    
    def test_end_to_end_profile_creation_workflow(self):
        """Test complete profile creation and update workflow"""
        logger.info("🧪 Testing end-to-end profile creation workflow")
        
        username = 'test_integration_user_1'
        
        # Step 1: Create V3 analysis data
        analysis_data = self._create_test_analysis_data(username, score=88.5)
        
        # Step 2: Save to database
        success = self.db_service.save_user_to_db(analysis_data)
        assert success, "Failed to save user analysis data"
        
        # Step 3: Verify profile was created
        profile = self.db_service.get_user_profile(username)
        assert profile is not None, "Profile not found after creation"
        assert profile['github_username'] == username
        assert profile['overall_score'] == 88.5
        assert profile['scan_completed'] is True
        
        # Step 4: Update profile completion data
        profile_data = {
            'full_name': 'Test Integration User',
            'university': 'Test University',
            'district': 'Test District',
            'work_status': 'student',
            'graduation_year': 2024,
            'bio': 'Test bio for integration testing'
        }
        
        update_success = self.db_service.update_profile_completion(username, profile_data)
        assert update_success, "Failed to update profile completion"
        
        # Step 5: Verify profile completion
        updated_profile = self.db_service.get_user_profile(username)
        assert updated_profile['full_name'] == 'Test Integration User'
        assert updated_profile['university'] == 'Test University'
        assert updated_profile['profile_completed'] is True
        
        # Step 6: Verify rankings are calculated
        rankings = self.db_service.get_user_rankings(username)
        assert rankings is not None, "Rankings not calculated"
        assert 'global_rank' in rankings
        assert 'global_percentile' in rankings
        
        logger.info("✅ End-to-end profile creation workflow completed successfully")
    
    def test_v3_scan_to_recruiter_search_workflow(self):
        """Test V3 scan → database save → ranking calculation → recruiter search flow"""
        logger.info("🧪 Testing V3 scan to recruiter search workflow")
        
        # Create multiple test users for recruiter search
        test_users = [
            ('test_integration_user_1', 92.5, 'MIT', 'Cambridge'),
            ('test_integration_user_2', 87.3, 'Stanford', 'Palo Alto')
        ]
        
        for username, score, university, district in test_users:
            # Step 1: V3 Analysis (simulated)
            analysis_data = self._create_test_analysis_data(username, score)
            
            # Step 2: Database save
            success = self.db_service.save_user_to_db(analysis_data)
            assert success, f"Failed to save analysis for {username}"
            
            # Step 3: Profile completion
            profile_data = {
                'full_name': f'Test User {username}',
                'university': university,
                'district': district,
                'work_status': 'student',
                'graduation_year': 2024,
                'is_public': True  # Make visible to recruiters
            }
            
            update_success = self.db_service.update_profile_completion(username, profile_data)
            assert update_success, f"Failed to update profile for {username}"
        
        # Step 4: Recruiter search
        candidates = self.db_service.search_recruiter_candidates(
            university='MIT',
            min_score=90.0,
            limit=10
        )
        
        assert len(candidates) >= 1, "No candidates found in recruiter search"
        
        # Verify the high-scoring MIT candidate is found
        mit_candidate = next((c for c in candidates if c['github_username'] == 'test_integration_user_1'), None)
        assert mit_candidate is not None, "MIT candidate not found in search results"
        assert mit_candidate['overall_score'] == 92.5
        assert mit_candidate['university'] == 'MIT'
        
        logger.info("✅ V3 scan to recruiter search workflow completed successfully")
    
    def test_profile_completion_visibility_workflow(self):
        """Test profile completion → visibility update → recruiter access flow"""
        logger.info("🧪 Testing profile completion visibility workflow")
        
        username = 'test_workflow_user'
        
        # Step 1: Create user with incomplete profile
        analysis_data = self._create_test_analysis_data(username, score=89.2)
        success = self.db_service.save_user_to_db(analysis_data)
        assert success, "Failed to save initial user data"
        
        # Step 2: Verify user is not visible to recruiters initially
        candidates = self.db_service.search_recruiter_candidates(limit=100)
        initial_candidate = next((c for c in candidates if c['github_username'] == username), None)
        assert initial_candidate is None, "User should not be visible to recruiters initially"
        
        # Step 3: Complete profile
        profile_data = {
            'full_name': 'Test Workflow User',
            'university': 'Test University',
            'district': 'Test District',
            'work_status': 'student',
            'graduation_year': 2024,
            'is_public': True
        }
        
        update_success = self.db_service.update_profile_completion(username, profile_data)
        assert update_success, "Failed to complete profile"
        
        # Step 4: Verify profile is now complete and public
        profile = self.db_service.get_user_profile(username)
        assert profile['profile_completed'] is True
        assert profile['is_public'] is True
        
        # Step 5: Verify user is now visible to recruiters
        candidates = self.db_service.search_recruiter_candidates(
            university='Test University',
            limit=100
        )
        
        visible_candidate = next((c for c in candidates if c['github_username'] == username), None)
        assert visible_candidate is not None, "User should be visible to recruiters after profile completion"
        assert visible_candidate['overall_score'] == 89.2
        
        logger.info("✅ Profile completion visibility workflow completed successfully")
    
    def test_concurrent_user_operations(self):
        """Test concurrent user operations (scan + profile update)"""
        logger.info("🧪 Testing concurrent user operations")
        
        username = 'test_concurrent_user_1'
        results = {'scan_success': False, 'update_success': False, 'errors': []}
        
        def concurrent_scan():
            """Simulate concurrent V3 scan operation"""
            try:
                analysis_data = self._create_test_analysis_data(username, score=91.7)
                success = self.db_service.save_user_to_db(analysis_data)
                results['scan_success'] = success
            except Exception as e:
                results['errors'].append(f"Scan error: {str(e)}")
        
        def concurrent_profile_update():
            """Simulate concurrent profile update"""
            try:
                # Wait a bit to ensure user exists
                time.sleep(0.1)
                
                profile_data = {
                    'full_name': 'Concurrent Test User',
                    'university': 'Concurrent University',
                    'district': 'Concurrent District',
                    'work_status': 'student'
                }
                
                success = self.db_service.update_profile_completion(username, profile_data)
                results['update_success'] = success
            except Exception as e:
                results['errors'].append(f"Update error: {str(e)}")
        
        # Start concurrent operations
        scan_thread = threading.Thread(target=concurrent_scan)
        update_thread = threading.Thread(target=concurrent_profile_update)
        
        scan_thread.start()
        update_thread.start()
        
        # Wait for completion
        scan_thread.join(timeout=10)
        update_thread.join(timeout=10)
        
        # Verify results
        assert results['scan_success'], f"Concurrent scan failed: {results['errors']}"
        assert results['update_success'], f"Concurrent update failed: {results['errors']}"
        assert len(results['errors']) == 0, f"Concurrent operations had errors: {results['errors']}"
        
        # Verify final state
        final_profile = self.db_service.get_user_profile(username)
        assert final_profile is not None, "Profile not found after concurrent operations"
        assert final_profile['overall_score'] == 91.7, "Scan data not preserved"
        assert final_profile['full_name'] == 'Concurrent Test User', "Profile update not preserved"
        
        logger.info("✅ Concurrent user operations completed successfully")
    
    def test_cache_integration_workflow(self):
        """Test caching integration in complete workflow"""
        logger.info("🧪 Testing cache integration workflow")
        
        if not self.cache or not self.cache.redis_client:
            pytest.skip("Redis cache not available for integration testing")
        
        username = 'test_integration_user_2'
        
        # Step 1: Create user data
        analysis_data = self._create_test_analysis_data(username, score=86.4)
        success = self.db_service.save_user_to_db(analysis_data)
        assert success, "Failed to save user data"
        
        # Step 2: First cached access (cache miss)
        start_time = time.time()
        profile1 = self.cached_db_service.get_user_profile(username)
        first_access_time = time.time() - start_time
        
        assert profile1 is not None, "Profile not found on first access"
        
        # Step 3: Second cached access (cache hit)
        start_time = time.time()
        profile2 = self.cached_db_service.get_user_profile(username)
        second_access_time = time.time() - start_time
        
        assert profile2 is not None, "Profile not found on second access"
        assert profile1 == profile2, "Cached profile differs from original"
        
        # Cache hit should be significantly faster
        assert second_access_time < first_access_time, "Cache hit not faster than cache miss"
        
        # Step 4: Update profile (should invalidate cache)
        profile_data = {'full_name': 'Updated Cache Test User'}
        update_success = self.cached_db_service.update_profile_completion(username, profile_data)
        assert update_success, "Failed to update profile"
        
        # Step 5: Verify cache invalidation
        updated_profile = self.cached_db_service.get_user_profile(username)
        assert updated_profile['full_name'] == 'Updated Cache Test User', "Cache not invalidated after update"
        
        # Step 6: Test leaderboard caching
        leaderboard1 = self.cached_db_service.get_leaderboard('global', limit=10)
        leaderboard2 = self.cached_db_service.get_leaderboard('global', limit=10)
        
        assert leaderboard1 == leaderboard2, "Leaderboard cache not working"
        
        logger.info("✅ Cache integration workflow completed successfully")
    
    def test_data_integrity_during_operations(self):
        """Test data integrity during various operations"""
        logger.info("🧪 Testing data integrity during operations")
        
        username = 'test_integrity_user'
        
        # Step 1: Create initial data
        analysis_data = self._create_test_analysis_data(username, score=88.9)
        success = self.db_service.save_user_to_db(analysis_data)
        assert success, "Failed to save initial data"
        
        # Step 2: Verify JSONB data integrity
        profile = self.db_service.get_user_profile(username)
        v3_data = profile.get('v3_analysis_data', {})
        
        assert isinstance(v3_data, dict), "V3 analysis data not properly stored as JSONB"
        assert 'languages' in v3_data, "Languages data missing from JSONB"
        assert 'repositories' in v3_data, "Repositories data missing from JSONB"
        assert len(v3_data['languages']) == 3, "Language data integrity compromised"
        
        # Step 3: Test multiple updates preserve data
        for i in range(3):
            new_score = 88.9 + i * 0.1
            updated_analysis = self._create_test_analysis_data(username, score=new_score)
            success = self.db_service.save_user_to_db(updated_analysis)
            assert success, f"Failed to update data on iteration {i}"
            
            # Verify score updated but structure preserved
            updated_profile = self.db_service.get_user_profile(username)
            assert updated_profile['overall_score'] == new_score, f"Score not updated on iteration {i}"
            
            updated_v3_data = updated_profile.get('v3_analysis_data', {})
            assert len(updated_v3_data['languages']) == 3, f"Language data corrupted on iteration {i}"
        
        # Step 4: Test profile completion preserves scan data
        profile_data = {
            'full_name': 'Data Integrity Test User',
            'university': 'Integrity University',
            'district': 'Integrity District'
        }
        
        update_success = self.db_service.update_profile_completion(username, profile_data)
        assert update_success, "Failed to update profile completion"
        
        final_profile = self.db_service.get_user_profile(username)
        assert final_profile['overall_score'] == 89.2, "Scan data corrupted by profile update"
        assert final_profile['full_name'] == 'Data Integrity Test User', "Profile data not saved"
        
        logger.info("✅ Data integrity testing completed successfully")

def run_integration_tests():
    """Run all integration tests"""
    logger.info("🚀 Starting Integration Tests for BroskiesHub V3")
    
    # Run pytest with verbose output
    import subprocess
    import sys
    
    result = subprocess.run([
        sys.executable, '-m', 'pytest', 
        __file__, 
        '-v', 
        '--tb=short',
        '--disable-warnings'
    ], capture_output=True, text=True)
    
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
    
    return result.returncode == 0

if __name__ == "__main__":
    success = run_integration_tests()
    exit(0 if success else 1)