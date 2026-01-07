"""
Property Test for Ranking Query Performance - Phase 4.5
Tests ranking query performance under load
"""

import sys
from pathlib import Path
import time
import random
import threading
from concurrent.futures import ThreadPoolExecutor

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

class TestRankingPerformance:
    """Property 4: Ranking Query Performance Tests"""
    
    @pytest.fixture
    def db_service(self):
        """Get database service for testing"""
        return get_db_service()
    
    def create_test_dataset(self, db_service, num_users=1000):
        """Create a test dataset with specified number of users"""
        print(f"📊 Creating test dataset with {num_users} users...")
        
        universities = ['MIT', 'Stanford', 'Harvard', 'Berkeley', 'CMU', 'Caltech', 'Princeton', 'Yale', 'Columbia', 'Cornell']
        districts = ['Cambridge', 'Palo Alto', 'Boston', 'San Francisco', 'Pittsburgh', 'Pasadena', 'Princeton', 'New Haven', 'New York', 'Ithaca']
        languages = ['Python', 'JavaScript', 'Java', 'C++', 'Go', 'Rust', 'TypeScript', 'C#', 'Ruby', 'PHP']
        work_statuses = ['ready_to_work', 'work_after_graduation', 'not_available']
        
        users_created = 0
        batch_size = 100
        
        for batch_start in range(0, num_users, batch_size):
            batch_end = min(batch_start + batch_size, num_users)
            batch_users = []
            
            for i in range(batch_start, batch_end):
                user_data = {
                    'username': f'perf_test_user_{i:04d}',
                    'email': f'user{i}@performance.test',
                    'overall_score': round(random.uniform(40.0, 100.0), 2),
                    'activity_score': round(random.uniform(30.0, 95.0), 2),
                    'primary_language': random.choice(languages),
                    'university': random.choice(universities),
                    'district': random.choice(districts),
                    'work_status': random.choice(work_statuses),
                    'graduation_year': random.randint(2020, 2025),
                    'total_stars': random.randint(0, 1000),
                    'total_commits': random.randint(50, 5000),
                    'total_lines': random.randint(1000, 100000),
                    'language_count': random.randint(1, 10),
                    'full_name': f'Test User {i}',
                    'profile_completed': random.choice([True, False]),
                    'is_public': random.choice([True, False]),
                    'languages': [
                        {
                            'name': random.choice(languages),
                            'count': random.randint(1, 20),
                            'percentage': round(random.uniform(10.0, 80.0), 2)
                        }
                        for _ in range(random.randint(1, 5))
                    ],
                    'repositories': [
                        {
                            'name': f'repo-{j}',
                            'stars': random.randint(0, 500),
                            'language': random.choice(languages)
                        }
                        for j in range(random.randint(1, 10))
                    ]
                }
                batch_users.append(user_data)
            
            # Save batch
            for user_data in batch_users:
                success = db_service.save_user_to_db(user_data)
                if success:
                    users_created += 1
            
            if batch_end % 200 == 0:
                print(f"  Created {batch_end}/{num_users} users...")
        
        print(f"✅ Created {users_created} test users")
        return users_created
    
    def cleanup_test_dataset(self, db_service):
        """Clean up test dataset"""
        try:
            with db_service.SessionLocal() as session:
                # Delete all performance test users
                deleted = session.query(UserProfile).filter(
                    UserProfile.github_username.like('perf_test_user_%')
                ).delete(synchronize_session=False)
                session.commit()
                print(f"🧹 Cleaned up {deleted} test users")
        except Exception as e:
            logger.warning(f"Cleanup failed: {str(e)}")
    
    def test_global_rankings_performance(self, db_service):
        """Test global rankings query performance"""
        print("\n🔍 Testing Global Rankings Performance...")
        
        # Test multiple query sizes
        limits = [10, 50, 100, 500]
        
        for limit in limits:
            start_time = time.time()
            
            # Test using database service
            leaderboard = db_service.get_leaderboard(scope='global', limit=limit)
            
            end_time = time.time()
            query_time_ms = (end_time - start_time) * 1000
            
            print(f"  Global rankings (limit={limit}): {query_time_ms:.2f}ms")
            
            # Performance target: sub-100ms for reasonable limits
            if limit <= 100:
                assert query_time_ms < 100, f"Global rankings query too slow: {query_time_ms:.2f}ms > 100ms"
            
            # Verify results
            assert len(leaderboard) <= limit, f"Returned more results than limit: {len(leaderboard)} > {limit}"
            
            if leaderboard:
                # Verify ordering (should be descending by score)
                scores = [entry['overall_score'] for entry in leaderboard if entry['overall_score'] is not None]
                assert scores == sorted(scores, reverse=True), "Results not properly ordered by score"
        
        logger.info("✅ Global rankings performance test passed")
    
    def test_user_rankings_performance(self, db_service):
        """Test individual user rankings query performance"""
        print("\n🔍 Testing User Rankings Performance...")
        
        # Get some test usernames
        with db_service.SessionLocal() as session:
            users = session.query(UserProfile.github_username).filter(
                UserProfile.github_username.like('perf_test_user_%')
            ).limit(20).all()
        
        if not users:
            print("⚠️ No test users found, skipping user rankings test")
            return
        
        total_time = 0
        successful_queries = 0
        
        for user in users[:10]:  # Test first 10 users
            username = user.github_username
            
            start_time = time.time()
            rankings = db_service.get_user_rankings(username)
            end_time = time.time()
            
            query_time_ms = (end_time - start_time) * 1000
            total_time += query_time_ms
            
            if rankings:
                successful_queries += 1
                
                # Verify ranking data structure
                assert 'global_rank' in rankings, "Missing global_rank in rankings"
                assert 'global_percentile' in rankings, "Missing global_percentile in rankings"
                assert rankings['github_username'] == username, "Username mismatch in rankings"
            
            print(f"  User rankings ({username}): {query_time_ms:.2f}ms")
            
            # Performance target: sub-100ms per user
            assert query_time_ms < 100, f"User rankings query too slow: {query_time_ms:.2f}ms > 100ms"
        
        avg_time = total_time / len(users[:10])
        print(f"  Average user rankings time: {avg_time:.2f}ms")
        
        logger.info("✅ User rankings performance test passed")
    
    def test_recruiter_search_performance(self, db_service):
        """Test recruiter candidate search performance"""
        print("\n🔍 Testing Recruiter Search Performance...")
        
        # Test different search scenarios
        search_scenarios = [
            {'university': 'MIT', 'limit': 50},
            {'work_status': 'ready_to_work', 'limit': 100},
            {'primary_language': 'Python', 'min_score': 70, 'limit': 50},
            {'university': 'Stanford', 'work_status': 'ready_to_work', 'limit': 25},
            {'graduation_year': 2024, 'limit': 30}
        ]
        
        for scenario in search_scenarios:
            start_time = time.time()
            
            candidates = db_service.search_recruiter_candidates(**scenario)
            
            end_time = time.time()
            query_time_ms = (end_time - start_time) * 1000
            
            scenario_desc = ', '.join([f"{k}={v}" for k, v in scenario.items()])
            print(f"  Recruiter search ({scenario_desc}): {query_time_ms:.2f}ms, {len(candidates)} results")
            
            # Performance target: sub-100ms for recruiter searches
            assert query_time_ms < 100, f"Recruiter search too slow: {query_time_ms:.2f}ms > 100ms"
            
            # Verify results don't exceed limit
            limit = scenario.get('limit', 50)
            assert len(candidates) <= limit, f"Too many results: {len(candidates)} > {limit}"
        
        logger.info("✅ Recruiter search performance test passed")
    
    def test_concurrent_ranking_queries(self, db_service):
        """Test ranking queries under concurrent load"""
        print("\n🔍 Testing Concurrent Ranking Queries...")
        
        def run_ranking_query(thread_id):
            """Run a ranking query in a thread"""
            try:
                start_time = time.time()
                
                # Alternate between different query types
                if thread_id % 3 == 0:
                    # Global leaderboard
                    result = db_service.get_leaderboard(scope='global', limit=50)
                elif thread_id % 3 == 1:
                    # University leaderboard
                    result = db_service.get_leaderboard(scope='university', scope_value='MIT', limit=30)
                else:
                    # Recruiter search
                    result = db_service.search_recruiter_candidates(work_status='ready_to_work', limit=25)
                
                end_time = time.time()
                query_time_ms = (end_time - start_time) * 1000
                
                return {
                    'thread_id': thread_id,
                    'query_time_ms': query_time_ms,
                    'result_count': len(result) if result else 0,
                    'success': True
                }
            except Exception as e:
                return {
                    'thread_id': thread_id,
                    'error': str(e),
                    'success': False
                }
        
        # Run concurrent queries
        num_threads = 10
        with ThreadPoolExecutor(max_workers=num_threads) as executor:
            futures = [executor.submit(run_ranking_query, i) for i in range(num_threads)]
            results = [future.result() for future in futures]
        
        # Analyze results
        successful_queries = [r for r in results if r['success']]
        failed_queries = [r for r in results if not r['success']]
        
        print(f"  Concurrent queries: {len(successful_queries)}/{num_threads} successful")
        
        if failed_queries:
            print(f"  Failed queries: {len(failed_queries)}")
            for failure in failed_queries:
                print(f"    Thread {failure['thread_id']}: {failure['error']}")
        
        # Performance analysis
        if successful_queries:
            query_times = [r['query_time_ms'] for r in successful_queries]
            avg_time = sum(query_times) / len(query_times)
            max_time = max(query_times)
            min_time = min(query_times)
            
            print(f"  Query times - Avg: {avg_time:.2f}ms, Min: {min_time:.2f}ms, Max: {max_time:.2f}ms")
            
            # Performance targets for concurrent queries
            assert avg_time < 150, f"Average concurrent query time too slow: {avg_time:.2f}ms > 150ms"
            assert max_time < 300, f"Max concurrent query time too slow: {max_time:.2f}ms > 300ms"
        
        # Require at least 80% success rate
        success_rate = len(successful_queries) / num_threads
        assert success_rate >= 0.8, f"Too many concurrent query failures: {success_rate:.1%} < 80%"
        
        logger.info("✅ Concurrent ranking queries test passed")
    
    def test_ranking_consistency(self, db_service):
        """Test that rankings are consistent across multiple queries"""
        print("\n🔍 Testing Ranking Consistency...")
        
        # Run the same query multiple times
        query_results = []
        
        for i in range(5):
            leaderboard = db_service.get_leaderboard(scope='global', limit=20)
            if leaderboard:
                # Extract usernames and scores for comparison
                result_data = [(entry['github_username'], entry['overall_score']) for entry in leaderboard]
                query_results.append(result_data)
        
        if len(query_results) < 2:
            print("⚠️ Not enough query results for consistency test")
            return
        
        # Check consistency
        first_result = query_results[0]
        for i, result in enumerate(query_results[1:], 1):
            assert result == first_result, f"Query {i+1} results differ from first query"
        
        print(f"  Consistency check: {len(query_results)} queries returned identical results")
        
        logger.info("✅ Ranking consistency test passed")

def run_ranking_performance_tests():
    """Run all ranking performance tests"""
    print("🧪 Running Ranking Query Performance Tests (Property 4)")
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
        test_instance = TestRankingPerformance()
        
        # Check if we have enough test data
        with db.SessionLocal() as session:
            user_count = session.query(UserProfile).filter(
                UserProfile.github_username.like('perf_test_user_%')
            ).count()
        
        print(f"📊 Found {user_count} existing test users")
        
        # Create test dataset if needed
        if user_count < 500:
            print("📊 Creating test dataset for performance testing...")
            test_instance.create_test_dataset(db, num_users=1000)
        else:
            print("✅ Using existing test dataset")
        
        # Run performance tests
        tests = [
            ("Global Rankings Performance", lambda: test_instance.test_global_rankings_performance(db)),
            ("User Rankings Performance", lambda: test_instance.test_user_rankings_performance(db)),
            ("Recruiter Search Performance", lambda: test_instance.test_recruiter_search_performance(db)),
            ("Concurrent Ranking Queries", lambda: test_instance.test_concurrent_ranking_queries(db)),
            ("Ranking Consistency", lambda: test_instance.test_ranking_consistency(db))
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
            print("🎉 All Ranking Performance tests PASSED!")
            
            # Optional: Clean up test data
            cleanup_choice = input("\n🧹 Clean up test dataset? (y/N): ").lower().strip()
            if cleanup_choice == 'y':
                test_instance.cleanup_test_dataset(db)
            
            return True
        else:
            print("⚠️ Some performance tests failed")
            return False
            
    except Exception as e:
        print(f"💥 Test suite error: {str(e)}")
        return False

if __name__ == "__main__":
    success = run_ranking_performance_tests()
    sys.exit(0 if success else 1)