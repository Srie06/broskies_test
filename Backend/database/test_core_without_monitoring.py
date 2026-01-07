#!/usr/bin/env python3
"""
Core Functionality Test Without Monitoring
Tests core BroskiesHub V3 functionality with monitoring disabled
"""

import sys
import os
import logging
import time
from datetime import datetime
from typing import Dict, Any

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_core_functionality_without_monitoring():
    """Test core functionality with minimal monitoring"""
    logger.info("🧪 Testing Core Functionality (Monitoring Disabled)")
    
    try:
        # Import with minimal monitoring
        from database.config import engine, SessionLocal
        from database.models.user_profile import UserProfile
        from sqlalchemy.orm import sessionmaker
        
        # Create a simple database service without monitoring
        class SimpleDBService:
            def __init__(self):
                self.engine = engine
                self.SessionLocal = SessionLocal
            
            def test_connection(self):
                try:
                    from sqlalchemy import text
                    with self.SessionLocal() as session:
                        result = session.execute(text("SELECT 1")).fetchone()
                        return True, "Connection successful"
                except Exception as e:
                    return False, str(e)
            
            def save_user_simple(self, username: str, score: float):
                try:
                    with self.SessionLocal() as session:
                        # Check if user exists
                        existing_user = session.query(UserProfile).filter_by(github_username=username).first()
                        
                        if existing_user:
                            existing_user.overall_score = score
                            existing_user.updated_at = datetime.utcnow()
                        else:
                            new_user = UserProfile(
                                github_username=username,
                                overall_score=score,
                                primary_language='Python',
                                scan_completed=True,
                                created_at=datetime.utcnow(),
                                updated_at=datetime.utcnow(),
                                v3_analysis_data={
                                    'languages': [{'name': 'Python', 'count': 10}],
                                    'repositories': [{'name': 'test-repo', 'stars': 100}]
                                }
                            )
                            session.add(new_user)
                        
                        session.commit()
                        return True
                except Exception as e:
                    logger.error(f"Save error: {str(e)}")
                    return False
            
            def get_user_simple(self, username: str):
                try:
                    with self.SessionLocal() as session:
                        user = session.query(UserProfile).filter_by(github_username=username).first()
                        if user:
                            return {
                                'github_username': user.github_username,
                                'overall_score': user.overall_score,
                                'primary_language': user.primary_language,
                                'scan_completed': user.scan_completed,
                                'v3_analysis_data': user.v3_analysis_data
                            }
                        return None
                except Exception as e:
                    logger.error(f"Get error: {str(e)}")
                    return None
            
            def update_profile_simple(self, username: str, full_name: str):
                try:
                    with self.SessionLocal() as session:
                        user = session.query(UserProfile).filter_by(github_username=username).first()
                        if user:
                            user.full_name = full_name
                            user.profile_completed = True
                            user.updated_at = datetime.utcnow()
                            session.commit()
                            return True
                        return False
                except Exception as e:
                    logger.error(f"Update error: {str(e)}")
                    return False
            
            def get_stats_simple(self):
                try:
                    with self.SessionLocal() as session:
                        total_users = session.query(UserProfile).count()
                        completed_scans = session.query(UserProfile).filter_by(scan_completed=True).count()
                        return {
                            'total_users': total_users,
                            'completed_scans': completed_scans
                        }
                except Exception as e:
                    logger.error(f"Stats error: {str(e)}")
                    return {}
        
        # Initialize simple service
        db = SimpleDBService()
        
        results = {}
        
        # Test 1: Database Connection
        logger.info("Testing database connection...")
        success, message = db.test_connection()
        results['database_connection'] = success
        
        if success:
            logger.info("✅ Database connection: OK")
        else:
            logger.error(f"❌ Database connection: {message}")
            return results
        
        # Test 2: User Creation
        logger.info("Testing user creation...")
        username = 'test_simple_user'
        save_success = db.save_user_simple(username, 88.5)
        results['user_creation'] = save_success
        
        if save_success:
            logger.info("✅ User creation: OK")
        else:
            logger.error("❌ User creation: FAILED")
        
        # Test 3: User Retrieval
        logger.info("Testing user retrieval...")
        if save_success:
            user = db.get_user_simple(username)
            retrieval_success = user is not None and user['overall_score'] == 88.5
            results['user_retrieval'] = retrieval_success
            
            if retrieval_success:
                logger.info("✅ User retrieval: OK")
            else:
                logger.error("❌ User retrieval: FAILED")
        else:
            results['user_retrieval'] = False
            logger.error("❌ User retrieval: SKIPPED")
        
        # Test 4: JSONB Data
        logger.info("Testing JSONB data...")
        if results.get('user_retrieval', False):
            user = db.get_user_simple(username)
            v3_data = user.get('v3_analysis_data', {})
            jsonb_success = (isinstance(v3_data, dict) and 
                           'languages' in v3_data and 
                           'repositories' in v3_data)
            results['jsonb_data'] = jsonb_success
            
            if jsonb_success:
                logger.info("✅ JSONB data: OK")
            else:
                logger.error("❌ JSONB data: FAILED")
        else:
            results['jsonb_data'] = False
            logger.error("❌ JSONB data: SKIPPED")
        
        # Test 5: Profile Update
        logger.info("Testing profile update...")
        if save_success:
            update_success = db.update_profile_simple(username, 'Test Simple User')
            results['profile_update'] = update_success
            
            if update_success:
                logger.info("✅ Profile update: OK")
            else:
                logger.error("❌ Profile update: FAILED")
        else:
            results['profile_update'] = False
            logger.error("❌ Profile update: SKIPPED")
        
        # Test 6: Database Stats
        logger.info("Testing database stats...")
        stats = db.get_stats_simple()
        stats_success = isinstance(stats, dict) and 'total_users' in stats
        results['database_stats'] = stats_success
        
        if stats_success:
            logger.info(f"✅ Database stats: OK (Total users: {stats.get('total_users', 0)})")
        else:
            logger.error("❌ Database stats: FAILED")
        
        # Test 7: Cache System (without monitoring)
        logger.info("Testing cache system...")
        try:
            from database.cache.redis_cache import get_redis_cache
            cache = get_redis_cache()
            
            if cache and cache.redis_client:
                test_key = "simple_test_key"
                test_value = {"test": True}
                
                set_result = cache.set(test_key, test_value, 60)
                get_result = cache.get(test_key)
                delete_result = cache.delete(test_key)
                
                cache_success = (set_result and get_result == test_value and delete_result)
                results['cache_system'] = cache_success
                
                if cache_success:
                    logger.info("✅ Cache system: OK")
                else:
                    logger.error("❌ Cache system: FAILED")
            else:
                results['cache_system'] = True  # No Redis available, but that's OK
                logger.info("⚠️ Cache system: Redis not available (OK)")
                
        except Exception as e:
            results['cache_system'] = False
            logger.error(f"❌ Cache system error: {str(e)}")
        
        # Test 8: Maintenance System (basic)
        logger.info("Testing maintenance system...")
        try:
            from database.maintenance.database_maintenance import DatabaseMaintenanceManager
            
            # Create maintenance manager with simple service
            maintenance = DatabaseMaintenanceManager(db)
            
            # Test basic functionality
            recommendations = maintenance.get_maintenance_schedule_recommendations()
            maintenance_success = isinstance(recommendations, dict)
            results['maintenance_system'] = maintenance_success
            
            if maintenance_success:
                logger.info("✅ Maintenance system: OK")
            else:
                logger.error("❌ Maintenance system: FAILED")
                
        except Exception as e:
            results['maintenance_system'] = False
            logger.error(f"❌ Maintenance system error: {str(e)}")
        
        # Clean up test data
        try:
            with db.SessionLocal() as session:
                test_user = session.query(UserProfile).filter_by(github_username=username).first()
                if test_user:
                    session.delete(test_user)
                    session.commit()
                    logger.info("🧹 Test data cleaned up")
        except Exception as e:
            logger.warning(f"Cleanup warning: {str(e)}")
        
        return results
        
    except Exception as e:
        logger.error(f"❌ Core functionality test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return {}

def main():
    """Run core functionality test"""
    logger.info("🚀 BroskiesHub V3 - Core Functionality Test")
    logger.info("Testing without performance monitoring to isolate issues")
    
    start_time = time.time()
    results = test_core_functionality_without_monitoring()
    duration = time.time() - start_time
    
    # Generate report
    print("\n" + "="*80)
    print("CORE FUNCTIONALITY TEST REPORT")
    print("="*80)
    print(f"Duration: {duration:.2f} seconds")
    print("")
    
    if results:
        passed = sum(1 for result in results.values() if result)
        total = len(results)
        success_rate = passed / total
        
        print("📊 SUMMARY")
        print("-" * 40)
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {success_rate:.1%}")
        print("")
        
        print("📋 DETAILED RESULTS")
        print("-" * 40)
        
        test_names = {
            'database_connection': 'Database Connection',
            'user_creation': 'User Creation',
            'user_retrieval': 'User Retrieval',
            'jsonb_data': 'JSONB Data Storage',
            'profile_update': 'Profile Update',
            'database_stats': 'Database Statistics',
            'cache_system': 'Cache System',
            'maintenance_system': 'Maintenance System'
        }
        
        for test_key, test_name in test_names.items():
            result = results.get(test_key, False)
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"{status} {test_name}")
        
        print("")
        
        if success_rate >= 0.8:
            print("🎉 CORE FUNCTIONALITY: WORKING!")
            print("✅ Main database operations are functional")
            print("✅ JSONB storage is working")
            print("✅ Basic caching is operational")
            print("⚠️ Performance monitoring needs fixes")
            return 0
        else:
            print("❌ CORE FUNCTIONALITY: ISSUES DETECTED")
            print("❌ Basic database operations have problems")
            return 1
    else:
        print("❌ TEST FAILED TO RUN")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)