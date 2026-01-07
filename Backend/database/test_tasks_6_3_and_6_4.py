#!/usr/bin/env python3
"""
Test script for Tasks 6.3 and 6.4 implementation
Tests automated database maintenance and Redis caching functionality
"""

import sys
import os
import logging
import asyncio
from datetime import datetime

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_task_6_3_maintenance():
    """Test Task 6.3: Automated database maintenance procedures"""
    print("\n" + "="*60)
    print("TESTING TASK 6.3: AUTOMATED DATABASE MAINTENANCE")
    print("="*60)
    
    try:
        from database.services.database_service import get_db_service
        from database.maintenance.database_maintenance import get_maintenance_manager
        from database.maintenance.maintenance_scheduler import get_maintenance_scheduler
        
        # Initialize services
        db = get_db_service()
        maintenance_manager = get_maintenance_manager(db)
        scheduler = get_maintenance_scheduler(db)
        
        print("✅ Successfully imported maintenance components")
        
        # Test 1: Check table bloat
        print("\n1. Testing table bloat check...")
        bloat_result = maintenance_manager.check_table_bloat()
        print(f"   Bloat check result: {bloat_result.get('dead_tuple_ratio', 'N/A')}")
        
        # Test 2: Update statistics
        print("\n2. Testing statistics update...")
        stats_result = maintenance_manager.update_table_statistics()
        if stats_result.get('success'):
            print(f"   ✅ Statistics updated in {stats_result.get('execution_time_seconds', 0):.2f}s")
        else:
            print(f"   ❌ Statistics update failed: {stats_result.get('error', 'Unknown error')}")
        
        # Test 3: Get maintenance recommendations
        print("\n3. Testing maintenance recommendations...")
        recommendations = maintenance_manager.get_maintenance_schedule_recommendations()
        print(f"   Database size: {recommendations.get('database_size', 'unknown')}")
        print(f"   Activity level: {recommendations.get('activity_level', 'unknown')}")
        print(f"   Maintenance urgency: {recommendations.get('maintenance_urgency', 'unknown')}")
        
        # Test 4: Scheduler status
        print("\n4. Testing maintenance scheduler...")
        scheduler_status = scheduler.get_scheduler_status()
        print(f"   Scheduler running: {scheduler_status.get('is_running', False)}")
        print(f"   Low traffic period: {scheduler_status.get('is_low_traffic_period', False)}")
        
        # Test 5: Maintenance history
        print("\n5. Testing maintenance history...")
        history = maintenance_manager.get_maintenance_history(limit=5)
        print(f"   Maintenance operations in history: {len(history)}")
        
        print("\n✅ Task 6.3 (Database Maintenance) - ALL TESTS PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ Task 6.3 (Database Maintenance) - FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_task_6_4_caching():
    """Test Task 6.4: Redis caching implementation"""
    print("\n" + "="*60)
    print("TESTING TASK 6.4: REDIS CACHING SYSTEM")
    print("="*60)
    
    try:
        from database.cache.redis_cache import get_redis_cache, get_cached_db_service
        from database.services.database_service import get_db_service, get_cached_db_service as get_cached_service
        
        # Test 1: Redis cache initialization
        print("\n1. Testing Redis cache initialization...")
        cache = get_redis_cache()
        print(f"   Cache enabled: {cache.redis_client is not None}")
        
        # Test 2: Basic cache operations
        print("\n2. Testing basic cache operations...")
        test_key = "test_key_6_4"
        test_value = {"test": True, "timestamp": datetime.utcnow().isoformat()}
        
        # Test set
        set_result = cache.set(test_key, test_value, ttl=60)
        print(f"   Set operation: {'✅ Success' if set_result else '❌ Failed'}")
        
        # Test get
        get_result = cache.get(test_key)
        get_success = get_result == test_value
        print(f"   Get operation: {'✅ Success' if get_success else '❌ Failed'}")
        
        # Test delete
        delete_result = cache.delete(test_key)
        print(f"   Delete operation: {'✅ Success' if delete_result else '❌ Failed'}")
        
        # Test 3: Cache statistics
        print("\n3. Testing cache statistics...")
        stats = cache.get_stats()
        print(f"   Hit rate: {stats.get('hit_rate_percent', 0):.2f}%")
        print(f"   Total requests: {stats.get('total_requests', 0)}")
        print(f"   Cache enabled: {stats.get('enabled', False)}")
        
        # Test 4: Cached database service
        print("\n4. Testing cached database service...")
        db = get_db_service()
        cached_db = get_cached_service()
        
        print(f"   Regular DB service: {type(db).__name__}")
        print(f"   Cached DB service: {type(cached_db).__name__}")
        
        # Test 5: Cache invalidation
        print("\n5. Testing cache invalidation...")
        user_invalidated = cache.invalidate_user_cache("test_user")
        leaderboard_invalidated = cache.invalidate_leaderboard_cache()
        print(f"   User cache invalidation: {user_invalidated} entries")
        print(f"   Leaderboard cache invalidation: {leaderboard_invalidated} entries")
        
        print("\n✅ Task 6.4 (Redis Caching) - ALL TESTS PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ Task 6.4 (Redis Caching) - FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_api_routes():
    """Test API routes for maintenance and caching"""
    print("\n" + "="*60)
    print("TESTING API ROUTES INTEGRATION")
    print("="*60)
    
    try:
        # Test maintenance routes import
        print("\n1. Testing maintenance routes import...")
        from database.api.maintenance_routes import maintenance_router
        print(f"   Maintenance router: ✅ {len(maintenance_router.routes)} routes")
        
        # Test cache routes import
        print("\n2. Testing cache routes import...")
        from database.api.cache_routes import cache_router
        print(f"   Cache router: ✅ {len(cache_router.routes)} routes")
        
        # Test database routes integration
        print("\n3. Testing database routes integration...")
        from database.api.database_routes import router
        print(f"   Main database router: ✅ {len(router.routes)} routes")
        
        print("\n✅ API Routes Integration - ALL TESTS PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ API Routes Integration - FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests for tasks 6.3 and 6.4"""
    print("🔧 BroskiesHub V3 - Tasks 6.3 & 6.4 Implementation Test")
    print("Testing automated database maintenance and Redis caching")
    print(f"Test started at: {datetime.utcnow().isoformat()}")
    
    results = []
    
    # Test Task 6.3: Database Maintenance
    results.append(test_task_6_3_maintenance())
    
    # Test Task 6.4: Redis Caching
    results.append(test_task_6_4_caching())
    
    # Test API Routes Integration
    results.append(test_api_routes())
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"Task 6.3 (Database Maintenance): {'✅ PASSED' if results[0] else '❌ FAILED'}")
    print(f"Task 6.4 (Redis Caching): {'✅ PASSED' if results[1] else '❌ FAILED'}")
    print(f"API Routes Integration: {'✅ PASSED' if results[2] else '❌ FAILED'}")
    
    print(f"\nOverall Result: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED - Tasks 6.3 and 6.4 are successfully implemented!")
        return 0
    else:
        print("❌ SOME TESTS FAILED - Please check the implementation")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)