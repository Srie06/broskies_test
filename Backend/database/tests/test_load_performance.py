#!/usr/bin/env python3
"""
Load Testing and Performance Tests - Task 9.4
Tests system performance under high load for BroskiesHub V3
"""

import asyncio
import concurrent.futures
import time
import threading
import random
import statistics
from datetime import datetime, timedelta
from typing import Dict, Any, List, Tuple
import logging
import json

# Test configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LoadTestRunner:
    """Load testing framework for database operations"""
    
    def __init__(self):
        try:
            from database.services.database_service import get_db_service, get_cached_db_service
            from database.cache.redis_cache import get_redis_cache
            
            self.db_service = get_db_service()
            self.cached_db_service = get_cached_db_service()
            self.cache = get_redis_cache()
            
            self.test_results = {}
            self.test_users = []
            
        except Exception as e:
            logger.error(f"Failed to initialize load test environment: {str(e)}")
            raise
    
    def generate_test_user_data(self, user_id: int) -> Dict[str, Any]:
        """Generate realistic test user data"""
        languages = ['Python', 'JavaScript', 'TypeScript', 'Java', 'Go', 'Rust', 'C++', 'C#']
        universities = ['MIT', 'Stanford', 'Harvard', 'Berkeley', 'CMU', 'Caltech', 'Princeton', 'Yale']
        districts = ['Cambridge', 'Palo Alto', 'Boston', 'San Francisco', 'Pittsburgh', 'Pasadena', 'Princeton', 'New Haven']
        
        primary_lang = random.choice(languages)
        university = random.choice(universities)
        district = random.choice(districts)
        
        return {
            'username': f'load_test_user_{user_id}',
            'overall_score': round(random.uniform(60.0, 99.0), 2),
            'primary_language': primary_lang,
            'total_repositories': random.randint(5, 100),
            'public_repositories': random.randint(3, 80),
            'followers': random.randint(0, 1000),
            'following': random.randint(0, 500),
            'total_stars': random.randint(0, 5000),
            'total_forks': random.randint(0, 1000),
            'contribution_years': random.randint(1, 10),
            'languages': [
                {
                    'name': primary_lang,
                    'count': random.randint(5, 30),
                    'percentage': random.uniform(40.0, 80.0),
                    'total_lines': random.randint(10000, 100000),
                    'used_in_repo_count': random.randint(5, 25)
                }
            ],
            'repositories': [
                {
                    'name': f'project_{i}',
                    'description': f'Test project {i}',
                    'languages_used': [primary_lang],
                    'stars': random.randint(0, 500),
                    'forks': random.randint(0, 100),
                    'importance_score': random.uniform(70.0, 95.0),
                    'complexity_analysis': {
                        'complexity_score': random.uniform(5.0, 10.0),
                        'maintainability': random.choice(['low', 'medium', 'high'])
                    }
                } for i in range(random.randint(1, 5))
            ],
            'code_metrics': {
                'total_lines': random.randint(10000, 200000),
                'total_files': random.randint(50, 1000),
                'complexity_score': random.uniform(5.0, 10.0),
                'documentation_ratio': random.uniform(0.3, 0.9),
                'test_coverage': random.uniform(0.4, 0.95)
            },
            'github_profile': {
                'contributions': random.randint(100, 2000),
                'longest_streak': random.randint(10, 100)
            },
            'importance_category': random.choice(['flagship', 'significant', 'supporting']),
            'scan_completed': True,
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat(),
            # Profile completion data
            'full_name': f'Load Test User {user_id}',
            'university': university,
            'district': district,
            'work_status': random.choice(['student', 'employed', 'freelancer', 'unemployed']),
            'graduation_year': random.randint(2020, 2026),
            'is_public': random.choice([True, False])
        }
    
    def setup_test_data(self, num_users: int = 1000):
        """Create test dataset for load testing"""
        logger.info(f"🔧 Setting up {num_users} test users for load testing...")
        
        start_time = time.time()
        successful_creates = 0
        failed_creates = 0
        
        for i in range(num_users):
            try:
                user_data = self.generate_test_user_data(i)
                success = self.db_service.save_user_to_db(user_data)
                
                if success:
                    # Also complete the profile
                    profile_data = {
                        'full_name': user_data['full_name'],
                        'university': user_data['university'],
                        'district': user_data['district'],
                        'work_status': user_data['work_status'],
                        'graduation_year': user_data['graduation_year'],
                        'is_public': user_data['is_public']
                    }
                    
                    self.db_service.update_profile_completion(user_data['username'], profile_data)
                    self.test_users.append(user_data['username'])
                    successful_creates += 1
                else:
                    failed_creates += 1
                    
                if (i + 1) % 100 == 0:
                    logger.info(f"Created {i + 1}/{num_users} test users...")
                    
            except Exception as e:
                logger.error(f"Failed to create test user {i}: {str(e)}")
                failed_creates += 1
        
        setup_time = time.time() - start_time
        
        logger.info(f"✅ Test data setup complete: {successful_creates} users created, {failed_creates} failed in {setup_time:.2f}s")
        
        return successful_creates, failed_creates
    
    def cleanup_test_data(self):
        """Clean up test data after load testing"""
        logger.info("🧹 Cleaning up test data...")
        
        try:
            with self.db_service.SessionLocal() as session:
                from database.models.user_profile import UserProfile
                
                # Delete all load test users
                deleted_count = session.query(UserProfile).filter(
                    UserProfile.github_username.like('load_test_user_%')
                ).delete(synchronize_session=False)
                
                session.commit()
                
                logger.info(f"✅ Cleaned up {deleted_count} test users")
                
                # Clear cache
                if self.cache and self.cache.redis_client:
                    self.cache.clear_all()
                    logger.info("✅ Cleared cache")
                
        except Exception as e:
            logger.error(f"Failed to cleanup test data: {str(e)}")
    
    def measure_operation_performance(self, operation_func, *args, **kwargs) -> Tuple[Any, float]:
        """Measure the performance of a database operation"""
        start_time = time.time()
        try:
            result = operation_func(*args, **kwargs)
            execution_time = time.time() - start_time
            return result, execution_time
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"Operation failed in {execution_time:.3f}s: {str(e)}")
            return None, execution_time
    
    def test_ranking_query_performance(self, target_users: int = 100000) -> Dict[str, Any]:
        """Test ranking queries with large dataset (Requirement: sub-100ms)"""
        logger.info(f"🏃 Testing ranking query performance with {len(self.test_users)} users...")
        
        if len(self.test_users) < 100:
            logger.warning("Not enough test users for meaningful ranking performance test")
            return {'skipped': True, 'reason': 'Insufficient test data'}
        
        results = {
            'test_name': 'ranking_query_performance',
            'target_time_ms': 100,
            'user_count': len(self.test_users),
            'operations': {}
        }
        
        # Test different ranking operations
        test_operations = [
            ('get_user_rankings', lambda: self.db_service.get_user_rankings(random.choice(self.test_users))),
            ('global_leaderboard', lambda: self.db_service.get_leaderboard('global', limit=100)),
            ('university_leaderboard', lambda: self.db_service.get_leaderboard('university', 'MIT', limit=50)),
            ('district_leaderboard', lambda: self.db_service.get_leaderboard('district', 'Cambridge', limit=50))
        ]
        
        for operation_name, operation_func in test_operations:
            logger.info(f"Testing {operation_name}...")
            
            execution_times = []
            successful_operations = 0
            failed_operations = 0
            
            # Run each operation multiple times
            for i in range(20):
                result, exec_time = self.measure_operation_performance(operation_func)
                execution_times.append(exec_time * 1000)  # Convert to milliseconds
                
                if result is not None:
                    successful_operations += 1
                else:
                    failed_operations += 1
            
            # Calculate statistics
            if execution_times:
                avg_time = statistics.mean(execution_times)
                median_time = statistics.median(execution_times)
                p95_time = sorted(execution_times)[int(0.95 * len(execution_times))]
                p99_time = sorted(execution_times)[int(0.99 * len(execution_times))]
                min_time = min(execution_times)
                max_time = max(execution_times)
                
                results['operations'][operation_name] = {
                    'avg_time_ms': round(avg_time, 2),
                    'median_time_ms': round(median_time, 2),
                    'p95_time_ms': round(p95_time, 2),
                    'p99_time_ms': round(p99_time, 2),
                    'min_time_ms': round(min_time, 2),
                    'max_time_ms': round(max_time, 2),
                    'successful_operations': successful_operations,
                    'failed_operations': failed_operations,
                    'meets_requirement': p95_time < 100  # 95th percentile should be under 100ms
                }
                
                logger.info(f"  {operation_name}: avg={avg_time:.1f}ms, p95={p95_time:.1f}ms, meets_req={p95_time < 100}")
        
        return results
    
    def test_concurrent_upsert_operations(self, concurrent_operations: int = 100) -> Dict[str, Any]:
        """Test concurrent upsert operations"""
        logger.info(f"🔄 Testing {concurrent_operations} concurrent upsert operations...")
        
        results = {
            'test_name': 'concurrent_upsert_operations',
            'concurrent_operations': concurrent_operations,
            'successful_operations': 0,
            'failed_operations': 0,
            'execution_times': [],
            'errors': []
        }
        
        def concurrent_upsert(user_id: int) -> Tuple[bool, float, str]:
            """Perform a single upsert operation"""
            start_time = time.time()
            try:
                user_data = self.generate_test_user_data(f"concurrent_{user_id}")
                success = self.db_service.save_user_to_db(user_data)
                execution_time = time.time() - start_time
                return success, execution_time, ""
            except Exception as e:
                execution_time = time.time() - start_time
                return False, execution_time, str(e)
        
        # Use ThreadPoolExecutor for concurrent operations
        with concurrent.futures.ThreadPoolExecutor(max_workers=concurrent_operations) as executor:
            start_time = time.time()
            
            # Submit all operations
            futures = [executor.submit(concurrent_upsert, i) for i in range(concurrent_operations)]
            
            # Collect results
            for future in concurrent.futures.as_completed(futures):
                success, exec_time, error = future.result()
                
                results['execution_times'].append(exec_time)
                
                if success:
                    results['successful_operations'] += 1
                else:
                    results['failed_operations'] += 1
                    if error:
                        results['errors'].append(error)
        
        total_time = time.time() - start_time
        
        # Calculate statistics
        if results['execution_times']:
            results['avg_execution_time'] = statistics.mean(results['execution_times'])
            results['median_execution_time'] = statistics.median(results['execution_times'])
            results['max_execution_time'] = max(results['execution_times'])
            results['min_execution_time'] = min(results['execution_times'])
        
        results['total_time'] = total_time
        results['operations_per_second'] = concurrent_operations / total_time
        results['success_rate'] = results['successful_operations'] / concurrent_operations
        
        logger.info(f"  Concurrent upserts: {results['successful_operations']}/{concurrent_operations} successful")
        logger.info(f"  Success rate: {results['success_rate']:.2%}")
        logger.info(f"  Operations per second: {results['operations_per_second']:.1f}")
        
        return results
    
    def test_recruiter_search_performance(self) -> Dict[str, Any]:
        """Test recruiter search performance under load"""
        logger.info("🔍 Testing recruiter search performance...")
        
        results = {
            'test_name': 'recruiter_search_performance',
            'search_operations': []
        }
        
        # Different search scenarios
        search_scenarios = [
            {'university': 'MIT', 'min_score': 85.0},
            {'district': 'Palo Alto', 'work_status': 'student'},
            {'primary_language': 'Python', 'min_score': 80.0},
            {'graduation_year': 2024, 'min_score': 75.0},
            {'work_status': 'employed', 'min_score': 90.0}
        ]
        
        for i, search_params in enumerate(search_scenarios):
            logger.info(f"  Testing search scenario {i+1}: {search_params}")
            
            execution_times = []
            result_counts = []
            
            # Run each search multiple times
            for _ in range(10):
                result, exec_time = self.measure_operation_performance(
                    self.db_service.search_recruiter_candidates,
                    **search_params,
                    limit=50
                )
                
                execution_times.append(exec_time * 1000)  # Convert to ms
                if result:
                    result_counts.append(len(result))
                else:
                    result_counts.append(0)
            
            # Calculate statistics
            scenario_results = {
                'search_params': search_params,
                'avg_time_ms': round(statistics.mean(execution_times), 2),
                'max_time_ms': round(max(execution_times), 2),
                'avg_results': round(statistics.mean(result_counts), 1),
                'max_results': max(result_counts)
            }
            
            results['search_operations'].append(scenario_results)
            
            logger.info(f"    Avg time: {scenario_results['avg_time_ms']:.1f}ms, Avg results: {scenario_results['avg_results']:.1f}")
        
        return results
    
    def test_connection_pool_behavior(self, concurrent_connections: int = 50, duration: int = 30) -> Dict[str, Any]:
        """Test connection pool behavior under high concurrency"""
        logger.info(f"🏊 Testing connection pool with {concurrent_connections} concurrent connections for {duration}s...")
        
        results = {
            'test_name': 'connection_pool_behavior',
            'concurrent_connections': concurrent_connections,
            'duration_seconds': duration,
            'operations_completed': 0,
            'operations_failed': 0,
            'pool_exhaustion_events': 0,
            'avg_operation_time': 0.0
        }
        
        operation_times = []
        stop_event = threading.Event()
        
        def connection_worker():
            """Worker function that performs database operations"""
            while not stop_event.is_set():
                try:
                    start_time = time.time()
                    
                    # Perform a simple database operation
                    stats = self.db_service.get_database_stats()
                    
                    operation_time = time.time() - start_time
                    operation_times.append(operation_time)
                    results['operations_completed'] += 1
                    
                    # Small delay to prevent overwhelming
                    time.sleep(0.1)
                    
                except Exception as e:
                    results['operations_failed'] += 1
                    if 'pool' in str(e).lower() or 'connection' in str(e).lower():
                        results['pool_exhaustion_events'] += 1
        
        # Start worker threads
        threads = []
        for _ in range(concurrent_connections):
            thread = threading.Thread(target=connection_worker)
            thread.start()
            threads.append(thread)
        
        # Let them run for the specified duration
        time.sleep(duration)
        
        # Stop all threads
        stop_event.set()
        for thread in threads:
            thread.join(timeout=5)
        
        # Calculate results
        if operation_times:
            results['avg_operation_time'] = statistics.mean(operation_times)
            results['max_operation_time'] = max(operation_times)
            results['operations_per_second'] = results['operations_completed'] / duration
        
        logger.info(f"  Pool test: {results['operations_completed']} ops completed, {results['operations_failed']} failed")
        logger.info(f"  Pool exhaustion events: {results['pool_exhaustion_events']}")
        logger.info(f"  Operations per second: {results.get('operations_per_second', 0):.1f}")
        
        return results
    
    def test_cache_performance_under_load(self) -> Dict[str, Any]:
        """Test cache performance under high load"""
        logger.info("⚡ Testing cache performance under load...")
        
        if not self.cache or not self.cache.redis_client:
            return {'skipped': True, 'reason': 'Redis cache not available'}
        
        results = {
            'test_name': 'cache_performance_under_load',
            'cache_operations': {},
            'hit_rate_improvement': 0.0
        }
        
        # Test cache vs non-cache performance
        test_operations = [
            ('get_user_profile', lambda u: self.cached_db_service.get_user_profile(u)),
            ('get_database_stats', lambda: self.cached_db_service.get_database_stats()),
            ('get_leaderboard', lambda: self.cached_db_service.get_leaderboard('global', limit=50))
        ]
        
        for operation_name, operation_func in test_operations:
            logger.info(f"  Testing {operation_name} cache performance...")
            
            # Clear cache first
            self.cache.clear_all()
            
            # Test without cache (first access)
            no_cache_times = []
            for _ in range(10):
                if operation_name == 'get_user_profile':
                    result, exec_time = self.measure_operation_performance(
                        operation_func, random.choice(self.test_users[:100])
                    )
                else:
                    result, exec_time = self.measure_operation_performance(operation_func)
                
                no_cache_times.append(exec_time * 1000)
            
            # Test with cache (subsequent accesses)
            cache_times = []
            for _ in range(10):
                if operation_name == 'get_user_profile':
                    result, exec_time = self.measure_operation_performance(
                        operation_func, random.choice(self.test_users[:100])
                    )
                else:
                    result, exec_time = self.measure_operation_performance(operation_func)
                
                cache_times.append(exec_time * 1000)
            
            # Calculate improvement
            avg_no_cache = statistics.mean(no_cache_times)
            avg_cache = statistics.mean(cache_times)
            improvement = ((avg_no_cache - avg_cache) / avg_no_cache) * 100
            
            results['cache_operations'][operation_name] = {
                'avg_time_no_cache_ms': round(avg_no_cache, 2),
                'avg_time_cache_ms': round(avg_cache, 2),
                'performance_improvement_percent': round(improvement, 1)
            }
            
            logger.info(f"    {operation_name}: {improvement:.1f}% improvement with cache")
        
        # Get cache statistics
        cache_stats = self.cache.get_stats()
        results['final_cache_stats'] = cache_stats
        
        return results
    
    def run_comprehensive_load_test(self, num_test_users: int = 1000) -> Dict[str, Any]:
        """Run comprehensive load testing suite"""
        logger.info("🚀 Starting Comprehensive Load Testing Suite")
        logger.info(f"Target: {num_test_users} test users")
        
        overall_start_time = time.time()
        
        # Setup test data
        successful_creates, failed_creates = self.setup_test_data(num_test_users)
        
        if successful_creates < 100:
            logger.error("Insufficient test data created. Aborting load tests.")
            return {'error': 'Insufficient test data'}
        
        # Run all load tests
        test_results = {
            'test_suite': 'comprehensive_load_test',
            'start_time': datetime.utcnow().isoformat(),
            'test_users_created': successful_creates,
            'test_users_failed': failed_creates,
            'tests': {}
        }
        
        try:
            # Test 1: Ranking Query Performance
            logger.info("\n" + "="*60)
            test_results['tests']['ranking_performance'] = self.test_ranking_query_performance()
            
            # Test 2: Concurrent Upsert Operations
            logger.info("\n" + "="*60)
            test_results['tests']['concurrent_upserts'] = self.test_concurrent_upsert_operations(100)
            
            # Test 3: Recruiter Search Performance
            logger.info("\n" + "="*60)
            test_results['tests']['recruiter_search'] = self.test_recruiter_search_performance()
            
            # Test 4: Connection Pool Behavior
            logger.info("\n" + "="*60)
            test_results['tests']['connection_pool'] = self.test_connection_pool_behavior(30, 20)
            
            # Test 5: Cache Performance
            logger.info("\n" + "="*60)
            test_results['tests']['cache_performance'] = self.test_cache_performance_under_load()
            
        except Exception as e:
            logger.error(f"Load test failed: {str(e)}")
            test_results['error'] = str(e)
        
        finally:
            # Cleanup
            self.cleanup_test_data()
        
        test_results['total_duration'] = time.time() - overall_start_time
        test_results['end_time'] = datetime.utcnow().isoformat()
        
        return test_results
    
    def generate_load_test_report(self, results: Dict[str, Any]) -> str:
        """Generate a comprehensive load test report"""
        report = []
        report.append("="*80)
        report.append("BROSKIESHUB V3 - LOAD TESTING REPORT")
        report.append("="*80)
        report.append(f"Test Suite: {results.get('test_suite', 'Unknown')}")
        report.append(f"Start Time: {results.get('start_time', 'Unknown')}")
        report.append(f"End Time: {results.get('end_time', 'Unknown')}")
        report.append(f"Total Duration: {results.get('total_duration', 0):.2f} seconds")
        report.append(f"Test Users Created: {results.get('test_users_created', 0)}")
        report.append("")
        
        if 'error' in results:
            report.append(f"❌ LOAD TESTING FAILED: {results['error']}")
            return "\n".join(report)
        
        tests = results.get('tests', {})
        
        # Ranking Performance Report
        if 'ranking_performance' in tests:
            ranking = tests['ranking_performance']
            report.append("📊 RANKING QUERY PERFORMANCE")
            report.append("-" * 40)
            
            for op_name, op_data in ranking.get('operations', {}).items():
                meets_req = "✅" if op_data.get('meets_requirement', False) else "❌"
                report.append(f"{meets_req} {op_name}:")
                report.append(f"    Average: {op_data.get('avg_time_ms', 0):.1f}ms")
                report.append(f"    P95: {op_data.get('p95_time_ms', 0):.1f}ms (Target: <100ms)")
                report.append(f"    Success Rate: {op_data.get('successful_operations', 0)}/{op_data.get('successful_operations', 0) + op_data.get('failed_operations', 0)}")
            report.append("")
        
        # Concurrent Operations Report
        if 'concurrent_upserts' in tests:
            concurrent = tests['concurrent_upserts']
            report.append("🔄 CONCURRENT UPSERT OPERATIONS")
            report.append("-" * 40)
            report.append(f"Operations: {concurrent.get('concurrent_operations', 0)}")
            report.append(f"Success Rate: {concurrent.get('success_rate', 0):.2%}")
            report.append(f"Operations/Second: {concurrent.get('operations_per_second', 0):.1f}")
            report.append(f"Average Time: {concurrent.get('avg_execution_time', 0):.3f}s")
            report.append("")
        
        # Cache Performance Report
        if 'cache_performance' in tests:
            cache = tests['cache_performance']
            if not cache.get('skipped'):
                report.append("⚡ CACHE PERFORMANCE")
                report.append("-" * 40)
                
                for op_name, op_data in cache.get('cache_operations', {}).items():
                    improvement = op_data.get('performance_improvement_percent', 0)
                    status = "✅" if improvement > 50 else "⚠️" if improvement > 20 else "❌"
                    report.append(f"{status} {op_name}: {improvement:.1f}% improvement")
                
                cache_stats = cache.get('final_cache_stats', {})
                report.append(f"Final Hit Rate: {cache_stats.get('hit_rate_percent', 0):.1f}%")
                report.append("")
        
        # Connection Pool Report
        if 'connection_pool' in tests:
            pool = tests['connection_pool']
            report.append("🏊 CONNECTION POOL BEHAVIOR")
            report.append("-" * 40)
            report.append(f"Concurrent Connections: {pool.get('concurrent_connections', 0)}")
            report.append(f"Operations Completed: {pool.get('operations_completed', 0)}")
            report.append(f"Operations Failed: {pool.get('operations_failed', 0)}")
            report.append(f"Pool Exhaustion Events: {pool.get('pool_exhaustion_events', 0)}")
            report.append(f"Operations/Second: {pool.get('operations_per_second', 0):.1f}")
            report.append("")
        
        # Overall Assessment
        report.append("🎯 OVERALL ASSESSMENT")
        report.append("-" * 40)
        
        # Check if key requirements are met
        ranking_ok = False
        if 'ranking_performance' in tests:
            ranking_ops = tests['ranking_performance'].get('operations', {})
            ranking_ok = all(op.get('meets_requirement', False) for op in ranking_ops.values())
        
        concurrent_ok = False
        if 'concurrent_upserts' in tests:
            concurrent_ok = tests['concurrent_upserts'].get('success_rate', 0) > 0.95
        
        cache_ok = False
        if 'cache_performance' in tests and not tests['cache_performance'].get('skipped'):
            cache_ops = tests['cache_performance'].get('cache_operations', {})
            cache_ok = any(op.get('performance_improvement_percent', 0) > 50 for op in cache_ops.values())
        
        if ranking_ok and concurrent_ok:
            report.append("✅ SYSTEM PERFORMANCE: EXCELLENT")
            report.append("   - Ranking queries meet <100ms requirement")
            report.append("   - Concurrent operations handle high load")
            if cache_ok:
                report.append("   - Cache provides significant performance boost")
        else:
            report.append("⚠️ SYSTEM PERFORMANCE: NEEDS OPTIMIZATION")
            if not ranking_ok:
                report.append("   - Ranking queries may exceed 100ms requirement")
            if not concurrent_ok:
                report.append("   - Concurrent operations have high failure rate")
        
        report.append("")
        report.append("="*80)
        
        return "\n".join(report)

def run_load_tests(num_users: int = 1000):
    """Run comprehensive load testing"""
    try:
        runner = LoadTestRunner()
        results = runner.run_comprehensive_load_test(num_users)
        
        # Generate and save report
        report = runner.generate_load_test_report(results)
        
        # Save results to file
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        results_file = f"load_test_results_{timestamp}.json"
        report_file = f"load_test_report_{timestamp}.txt"
        
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        with open(report_file, 'w') as f:
            f.write(report)
        
        print(report)
        print(f"\nDetailed results saved to: {results_file}")
        print(f"Report saved to: {report_file}")
        
        return results
        
    except Exception as e:
        logger.error(f"Load testing failed: {str(e)}")
        return None

if __name__ == "__main__":
    import sys
    
    num_users = 1000
    if len(sys.argv) > 1:
        try:
            num_users = int(sys.argv[1])
        except ValueError:
            print("Usage: python test_load_performance.py [num_users]")
            sys.exit(1)
    
    print(f"🚀 Starting load tests with {num_users} test users...")
    results = run_load_tests(num_users)
    
    if results and 'error' not in results:
        print("✅ Load testing completed successfully!")
        sys.exit(0)
    else:
        print("❌ Load testing failed!")
        sys.exit(1)