#!/usr/bin/env python3
"""
Phase 9 Test Runner - Tasks 9.3 and 9.4
Runs integration tests and load tests for BroskiesHub V3
"""

import sys
import os
import logging
import subprocess
from datetime import datetime

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_integration_tests():
    """Run Task 9.3: Integration Tests"""
    print("\n" + "="*80)
    print("TASK 9.3: INTEGRATION TESTS")
    print("="*80)
    
    try:
        # Import and run integration tests
        from tests.test_integration_workflows import TestIntegrationWorkflows
        
        # Create test instance
        test_instance = TestIntegrationWorkflows()
        
        # Run individual tests
        tests = [
            ('End-to-End Profile Creation', test_instance.test_end_to_end_profile_creation_workflow),
            ('V3 Scan to Recruiter Search', test_instance.test_v3_scan_to_recruiter_search_workflow),
            ('Profile Completion Visibility', test_instance.test_profile_completion_visibility_workflow),
            ('Concurrent User Operations', test_instance.test_concurrent_user_operations),
            ('Cache Integration', test_instance.test_cache_integration_workflow),
            ('Data Integrity', test_instance.test_data_integrity_during_operations)
        ]
        
        passed_tests = 0
        failed_tests = 0
        
        for test_name, test_func in tests:
            try:
                print(f"\n🧪 Running: {test_name}")
                
                # Set up test environment
                test_instance.setup_test_environment()
                
                # Run the test
                test_func()
                
                print(f"✅ {test_name}: PASSED")
                passed_tests += 1
                
            except Exception as e:
                print(f"❌ {test_name}: FAILED - {str(e)}")
                failed_tests += 1
                logger.error(f"Integration test failed: {test_name} - {str(e)}")
        
        print(f"\n📊 Integration Test Results: {passed_tests}/{len(tests)} passed")
        
        return passed_tests == len(tests)
        
    except Exception as e:
        print(f"❌ Integration tests failed to run: {str(e)}")
        logger.error(f"Integration test runner failed: {str(e)}")
        return False

def run_load_tests(num_users: int = 500):
    """Run Task 9.4: Load Tests"""
    print("\n" + "="*80)
    print(f"TASK 9.4: LOAD TESTS ({num_users} test users)")
    print("="*80)
    
    try:
        from tests.test_load_performance import run_load_tests
        
        print(f"🚀 Starting load tests with {num_users} test users...")
        print("⚠️  This may take several minutes...")
        
        results = run_load_tests(num_users)
        
        if results and 'error' not in results:
            print("✅ Load testing completed successfully!")
            
            # Quick summary
            tests = results.get('tests', {})
            
            # Check ranking performance
            ranking_ok = False
            if 'ranking_performance' in tests:
                ranking_ops = tests['ranking_performance'].get('operations', {})
                ranking_ok = all(op.get('meets_requirement', False) for op in ranking_ops.values())
            
            # Check concurrent operations
            concurrent_ok = False
            if 'concurrent_upserts' in tests:
                concurrent_ok = tests['concurrent_upserts'].get('success_rate', 0) > 0.95
            
            print(f"\n📊 Load Test Summary:")
            print(f"   Ranking Performance: {'✅ PASSED' if ranking_ok else '❌ FAILED'}")
            print(f"   Concurrent Operations: {'✅ PASSED' if concurrent_ok else '❌ FAILED'}")
            print(f"   Test Users: {results.get('test_users_created', 0)}")
            print(f"   Duration: {results.get('total_duration', 0):.1f} seconds")
            
            return ranking_ok and concurrent_ok
        else:
            print("❌ Load testing failed!")
            return False
            
    except Exception as e:
        print(f"❌ Load tests failed to run: {str(e)}")
        logger.error(f"Load test runner failed: {str(e)}")
        return False

def run_basic_system_check():
    """Run basic system checks before testing"""
    print("\n" + "="*80)
    print("SYSTEM CHECKS")
    print("="*80)
    
    checks_passed = 0
    total_checks = 4
    
    # Check 1: Database connection
    try:
        from database.services.database_service import get_db_service
        db = get_db_service()
        success, message = db.test_connection()
        
        if success:
            print("✅ Database Connection: OK")
            checks_passed += 1
        else:
            print(f"❌ Database Connection: FAILED - {message}")
    except Exception as e:
        print(f"❌ Database Connection: ERROR - {str(e)}")
    
    # Check 2: Redis cache
    try:
        from database.cache.redis_cache import get_redis_cache
        cache = get_redis_cache()
        
        if cache.redis_client:
            # Test basic operation
            test_result = cache.set("health_check", {"test": True}, 60)
            if test_result:
                cache.delete("health_check")
                print("✅ Redis Cache: OK")
                checks_passed += 1
            else:
                print("❌ Redis Cache: FAILED - Cannot set/get values")
        else:
            print("⚠️ Redis Cache: DISABLED - Tests will run without caching")
            checks_passed += 1  # Don't fail for missing Redis
    except Exception as e:
        print(f"⚠️ Redis Cache: WARNING - {str(e)}")
        checks_passed += 1  # Don't fail for missing Redis
    
    # Check 3: Database tables
    try:
        from database.models.user_profile import UserProfile
        with db.SessionLocal() as session:
            count = session.query(UserProfile).count()
            print(f"✅ Database Tables: OK ({count} existing users)")
            checks_passed += 1
    except Exception as e:
        print(f"❌ Database Tables: ERROR - {str(e)}")
    
    # Check 4: Required dependencies
    try:
        import schedule
        import redis
        print("✅ Dependencies: OK (schedule, redis)")
        checks_passed += 1
    except ImportError as e:
        print(f"❌ Dependencies: MISSING - {str(e)}")
    
    print(f"\n📊 System Check Results: {checks_passed}/{total_checks} passed")
    
    return checks_passed >= 3  # Allow Redis to be optional

def main():
    """Run Phase 9 tests (Tasks 9.3 and 9.4)"""
    print("🧪 BroskiesHub V3 - Phase 9 Testing Suite")
    print("Tasks 9.3 (Integration Tests) and 9.4 (Load Tests)")
    print(f"Started at: {datetime.utcnow().isoformat()}")
    
    # Parse command line arguments
    run_integration = True
    run_load = True
    num_users = 500
    
    if len(sys.argv) > 1:
        if 'integration' in sys.argv[1].lower():
            run_load = False
        elif 'load' in sys.argv[1].lower():
            run_integration = False
        
        # Check for number of users
        for arg in sys.argv[1:]:
            if arg.isdigit():
                num_users = int(arg)
    
    results = []
    
    # System checks
    system_ok = run_basic_system_check()
    if not system_ok:
        print("\n❌ System checks failed. Please fix issues before running tests.")
        return 1
    
    # Run integration tests
    if run_integration:
        integration_passed = run_integration_tests()
        results.append(('Integration Tests (9.3)', integration_passed))
    
    # Run load tests
    if run_load:
        load_passed = run_load_tests(num_users)
        results.append(('Load Tests (9.4)', load_passed))
    
    # Final summary
    print("\n" + "="*80)
    print("PHASE 9 TEST SUMMARY")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    print(f"\nOverall Result: {passed}/{total} test suites passed")
    
    if passed == total:
        print("🎉 ALL PHASE 9 TESTS PASSED!")
        print("✅ Task 9.3 (Integration Tests): Complete")
        print("✅ Task 9.4 (Load Tests): Complete")
        print("\nSystem is ready for Phase 10 (Production Deployment)")
        return 0
    else:
        print("❌ SOME TESTS FAILED")
        print("Please review the test results and fix issues before proceeding.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)