"""
Property Tests for Upsert Atomicity and Profile Preservation - Phase 3.2
Tests concurrent operations and profile data preservation
"""

import sys
from pathlib import Path
import threading
import time
import random

# Add backend to path
backend_path = Path(__file__).parent.parent.parent
sys.path.append(str(backend_path))

import pytest
from database.services.database_service import get_db_service
from database.models.user_profile import UserProfile
from sqlalchemy import text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TestUpsertAtomicity:
    """Property 1: Upsert Atomicity & Property 2: Profile Data Preservation Tests"""
    
    @pytest.fixture
    def db_service(self):
        """Get database service for testing"""
        return get_db_service()
    
    def test_concurrent_upsert_operations(self, db_service):
        """Test that concurrent upsert operations don't cause data corruption"""
        username = 'test_concurrent_user'
        
        # Clean up any existing data
        self.cleanup_test_data(db_service, username)
        
        # Create initial user data
        initial_data = {
            'username': username,
            'email': 'test@concurrent.com',
            'overall_score': 75.0,
            'primary_language': 'Python',
            'total_stars': 100,
            'full_name': 'Initial Name',
            'university': 'Initial University',
            'district': 'Initial District',
            'languages': [{'name': 'Python', 'count': 10}],
            'repositories': [{'name': 'initial-repo', 'stars': 50}]
        }
        
        # Save initial data
        success = db_service.save_user_to_db(initial_data)
        assert success, "Failed to save initial data"
        
        # Define concurrent update functions
        def update_scores(thread_id):
            """Update scores concurrently"""
            for i in range(5):
                update_data = initial_data.copy()
                update_data['overall_score'] = 75.0 + (thread_id * 5) + i
                update_data['activity_score'] = 70.0 + (thread_id * 3) + i
                update_data['total_stars'] = 100 + (thread_id * 10) + i
                
                success = db_service.save_user_to_db(update_data)
                assert success, f"Thread {thread_id} update {i} failed"
                time.sleep(0.01)  # Small delay to increase concurrency chances
        
        def update_profile(thread_id):
            """Update profile data concurrently"""
            for i in range(5):
                profile_data = {
                    'full_name': f'Updated Name {thread_id}-{i}',
                    'bio': f'Updated bio from thread {thread_id} iteration {i}',
                    'company': f'Company {thread_id}'
                }
                
                success = db_service.update_profile_completion(username, profile_data)
                assert success, f"Thread {thread_id} profile update {i} failed"
                time.sleep(0.01)
        
        # Run concurrent operations
        threads = []
        
        # Start score update threads
        for i in range(3):
            thread = threading.Thread(target=update_scores, args=(i,))
            threads.append(thread)
            thread.start()
        
        # Start profile update threads
        for i in range(2):
            thread = threading.Thread(target=update_profile, args=(i + 10,))
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Verify data integrity after concurrent operations
        profile = db_service.get_user_profile(username, include_sensitive=True)
        assert profile is not None, "Profile should exist after concurrent operations"
        
        # Check that essential data is preserved
        assert profile['github_username'] == username
        assert profile['university'] == 'Initial University'  # Should be preserved
        assert profile['district'] == 'Initial District'      # Should be preserved
        assert profile['v3_analysis_data'] is not None        # JSONB data should exist
        assert 'languages' in profile['v3_analysis_data']     # JSONB structure preserved
        
        logger.info("✅ Concurrent upsert operations test passed")
        
        # Cleanup
        self.cleanup_test_data(db_service, username)
    
    def test_profile_preservation_across_scans(self, db_service):
        """Test that university/district are preserved across multiple scans"""
        username = 'test_preservation_user'
        
        # Clean up any existing data
        self.cleanup_test_data(db_service, username)
        
        # Step 1: Create initial scan data (no profile info)
        scan_data_1 = {
            'username': username,
            'email': 'test@preservation.com',
            'overall_score': 80.0,
            'primary_language': 'JavaScript',
            'total_stars': 200,
            'languages': [{'name': 'JavaScript', 'count': 15}],
            'repositories': [{'name': 'scan1-repo', 'stars': 100}]
        }
        
        success = db_service.save_user_to_db(scan_data_1)
        assert success, "Failed to save initial scan data"
        
        # Step 2: User completes profile
        profile_data = {
            'full_name': 'Test User',
            'university': 'MIT',
            'district': 'Cambridge',
            'work_status': 'ready_to_work',
            'graduation_year': 2024,
            'mobile_number': '+1234567890'
        }
        
        success = db_service.update_profile_completion(username, profile_data)
        assert success, "Failed to update profile completion"
        
        # Verify profile completion
        profile = db_service.get_user_profile(username, include_sensitive=True)
        assert profile['full_name'] == 'Test User'
        assert profile['university'] == 'MIT'
        assert profile['district'] == 'Cambridge'
        assert profile['profile_completed'] == True
        
        # Step 3: New scan with different data (should preserve profile)
        scan_data_2 = {
            'username': username,
            'email': 'test@preservation.com',
            'overall_score': 85.0,  # Updated score
            'primary_language': 'Python',  # Changed language
            'total_stars': 250,  # Updated stars
            'languages': [
                {'name': 'Python', 'count': 20},
                {'name': 'JavaScript', 'count': 10}
            ],
            'repositories': [
                {'name': 'scan2-repo', 'stars': 150},
                {'name': 'new-project', 'stars': 100}
            ]
        }
        
        success = db_service.save_user_to_db(scan_data_2)
        assert success, "Failed to save second scan data"
        
        # Step 4: Verify profile data is preserved
        updated_profile = db_service.get_user_profile(username, include_sensitive=True)
        
        # Profile data should be preserved
        assert updated_profile['full_name'] == 'Test User', "Full name should be preserved"
        assert updated_profile['university'] == 'MIT', "University should be preserved"
        assert updated_profile['district'] == 'Cambridge', "District should be preserved"
        assert updated_profile['work_status'] == 'ready_to_work', "Work status should be preserved"
        assert updated_profile['graduation_year'] == 2024, "Graduation year should be preserved"
        assert updated_profile['profile_completed'] == True, "Profile completed flag should be preserved"
        
        # Scan data should be updated
        assert updated_profile['overall_score'] == 85.0, "Overall score should be updated"
        assert updated_profile['primary_language'] == 'Python', "Primary language should be updated"
        assert updated_profile['total_stars'] == 250, "Total stars should be updated"
        
        # JSONB data should be updated
        v3_data = updated_profile['v3_analysis_data']
        assert len(v3_data['languages']) == 2, "Languages array should be updated"
        assert len(v3_data['repositories']) == 2, "Repositories array should be updated"
        
        logger.info("✅ Profile preservation across scans test passed")
        
        # Cleanup
        self.cleanup_test_data(db_service, username)
    
    def test_profile_completed_flag_preservation(self, db_service):
        """Test that profile_completed flag is never reset by scan updates"""
        username = 'test_flag_preservation'
        
        # Clean up any existing data
        self.cleanup_test_data(db_service, username)
        
        # Step 1: Initial scan (profile_completed = False)
        initial_scan = {
            'username': username,
            'email': 'test@flag.com',
            'overall_score': 70.0,
            'primary_language': 'Java',
            'languages': [{'name': 'Java', 'count': 8}]
        }
        
        success = db_service.save_user_to_db(initial_scan)
        assert success, "Failed to save initial scan"
        
        profile = db_service.get_user_profile(username)
        assert profile['profile_completed'] == False, "Initial profile should not be completed"
        
        # Step 2: Complete profile
        profile_completion = {
            'full_name': 'Java Developer',
            'university': 'Stanford',
            'district': 'Palo Alto'
        }
        
        success = db_service.update_profile_completion(username, profile_completion)
        assert success, "Failed to complete profile"
        
        profile = db_service.get_user_profile(username)
        assert profile['profile_completed'] == True, "Profile should be completed"
        
        # Step 3: Multiple subsequent scans (should not reset flag)
        for i in range(5):
            scan_update = {
                'username': username,
                'email': 'test@flag.com',
                'overall_score': 70.0 + i,
                'primary_language': 'Java',
                'total_stars': 50 + (i * 10),
                'languages': [{'name': 'Java', 'count': 8 + i}]
            }
            
            success = db_service.save_user_to_db(scan_update)
            assert success, f"Failed to save scan update {i}"
            
            # Verify flag is still True
            profile = db_service.get_user_profile(username)
            assert profile['profile_completed'] == True, f"Profile completed flag should remain True after scan {i}"
            assert profile['university'] == 'Stanford', f"University should be preserved after scan {i}"
        
        logger.info("✅ Profile completed flag preservation test passed")
        
        # Cleanup
        self.cleanup_test_data(db_service, username)
    
    def test_partial_scan_failure_recovery(self, db_service):
        """Test that partial scan failure doesn't corrupt existing data"""
        username = 'test_failure_recovery'
        
        # Clean up any existing data
        self.cleanup_test_data(db_service, username)
        
        # Step 1: Save valid initial data
        valid_data = {
            'username': username,
            'email': 'test@recovery.com',
            'overall_score': 88.0,
            'primary_language': 'Python',
            'total_stars': 300,
            'full_name': 'Recovery Test User',
            'university': 'Berkeley',
            'district': 'Berkeley',
            'languages': [{'name': 'Python', 'count': 25}],
            'repositories': [{'name': 'valid-repo', 'stars': 200}]
        }
        
        success = db_service.save_user_to_db(valid_data)
        assert success, "Failed to save valid initial data"
        
        # Complete profile
        profile_data = {'work_status': 'ready_to_work', 'graduation_year': 2023}
        success = db_service.update_profile_completion(username, profile_data)
        assert success, "Failed to complete profile"
        
        # Verify initial state
        initial_profile = db_service.get_user_profile(username, include_sensitive=True)
        assert initial_profile['overall_score'] == 88.0
        assert initial_profile['university'] == 'Berkeley'
        assert initial_profile['profile_completed'] == True
        
        # Step 2: Attempt to save invalid data (should fail)
        invalid_data = {
            'username': username,
            'email': 'test@recovery.com',
            'overall_score': 150.0,  # Invalid score > 100
            'primary_language': 'Python',
            'work_status': 'invalid_status',  # Invalid enum value
            'languages': [{'name': 'Python', 'count': 30}]
        }
        
        success = db_service.save_user_to_db(invalid_data)
        assert not success, "Invalid data save should fail"
        
        # Step 3: Verify original data is preserved
        preserved_profile = db_service.get_user_profile(username, include_sensitive=True)
        
        # Original data should be unchanged
        assert preserved_profile['overall_score'] == 88.0, "Original score should be preserved"
        assert preserved_profile['university'] == 'Berkeley', "University should be preserved"
        assert preserved_profile['district'] == 'Berkeley', "District should be preserved"
        assert preserved_profile['profile_completed'] == True, "Profile completed should be preserved"
        assert preserved_profile['total_stars'] == 300, "Total stars should be preserved"
        
        # JSONB data should be unchanged
        v3_data = preserved_profile['v3_analysis_data']
        assert len(v3_data['languages']) == 1, "Languages array should be unchanged"
        assert v3_data['languages'][0]['count'] == 25, "Language count should be unchanged"
        
        logger.info("✅ Partial scan failure recovery test passed")
        
        # Cleanup
        self.cleanup_test_data(db_service, username)
    
    def cleanup_test_data(self, db_service, username):
        """Clean up test data"""
        try:
            with db_service.SessionLocal() as session:
                user = session.query(UserProfile).filter_by(github_username=username).first()
                if user:
                    session.delete(user)
                    session.commit()
        except Exception as e:
            logger.warning(f"Cleanup failed for {username}: {str(e)}")

def run_upsert_atomicity_tests():
    """Run all upsert atomicity and profile preservation tests"""
    print("🧪 Running Upsert Atomicity & Profile Preservation Tests")
    print("=" * 70)
    
    try:
        db = get_db_service()
        
        # Test connection
        success, message = db.test_connection()
        if not success:
            print(f"❌ Database connection failed: {message}")
            return False
        
        print(f"✅ Connected to: {message}")
        
        # Create test instance
        test_instance = TestUpsertAtomicity()
        
        # Run tests
        tests = [
            ("Concurrent Upsert Operations", lambda: test_instance.test_concurrent_upsert_operations(db)),
            ("Profile Preservation Across Scans", lambda: test_instance.test_profile_preservation_across_scans(db)),
            ("Profile Completed Flag Preservation", lambda: test_instance.test_profile_completed_flag_preservation(db)),
            ("Partial Scan Failure Recovery", lambda: test_instance.test_partial_scan_failure_recovery(db))
        ]
        
        passed = 0
        for test_name, test_func in tests:
            try:
                print(f"\n🔍 Running {test_name}...")
                test_func()
                print(f"✅ {test_name} PASSED")
                passed += 1
            except Exception as e:
                print(f"❌ {test_name} FAILED: {str(e)}")
                import traceback
                traceback.print_exc()
        
        print(f"\n📊 Results: {passed}/{len(tests)} tests passed")
        
        if passed == len(tests):
            print("🎉 All Upsert Atomicity & Profile Preservation tests PASSED!")
            return True
        else:
            print("⚠️ Some tests failed")
            return False
            
    except Exception as e:
        print(f"💥 Test suite error: {str(e)}")
        return False

if __name__ == "__main__":
    success = run_upsert_atomicity_tests()
    sys.exit(0 if success else 1)