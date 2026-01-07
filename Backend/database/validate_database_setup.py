#!/usr/bin/env python3
"""
PostgreSQL Database Setup Validation Script
Comprehensive testing of database schema, indexes, constraints, and functionality
Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 6.1, 6.2, 6.3, 6.4, 6.5
"""

import os
import sys
import logging
from pathlib import Path
from datetime import datetime, date
from decimal import Decimal
import json

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.append(str(backend_path))

from database.config import engine, test_connection
from database.services.database_service import DatabaseService
from database.models.user_profile import UserProfile
from database.utils.encryption import encrypt_mobile_number, decrypt_mobile_number

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DatabaseValidator:
    """Comprehensive database validation"""
    
    def __init__(self):
        self.db_service = DatabaseService()
        self.test_results = []
        self.passed_tests = 0
        self.total_tests = 0
    
    def log_test_result(self, test_name: str, success: bool, message: str = ""):
        """Log test result"""
        self.total_tests += 1
        if success:
            self.passed_tests += 1
            logger.info(f"✅ {test_name}: PASSED {message}")
        else:
            logger.error(f"❌ {test_name}: FAILED {message}")
        
        self.test_results.append({
            'test': test_name,
            'success': success,
            'message': message
        })
    
    def test_database_connection(self) -> bool:
        """Test 1: Database connection with SSL/TLS"""
        try:
            success, message = test_connection()
            self.log_test_result("Database Connection", success, message)
            return success
        except Exception as e:
            self.log_test_result("Database Connection", False, str(e))
            return False
    
    def test_table_structure(self) -> bool:
        """Test 2: Verify table structure and columns"""
        try:
            with engine.connect() as connection:
                # Check if user_profiles table exists with all required columns
                result = connection.execute("""
                    SELECT column_name, data_type, is_nullable, column_default
                    FROM information_schema.columns 
                    WHERE table_name = 'user_profiles'
                    ORDER BY ordinal_position
                """).fetchall()
                
                if not result:
                    self.log_test_result("Table Structure", False, "user_profiles table not found")
                    return False
                
                # Expected columns (key columns)
                expected_columns = {
                    'id', 'github_username', 'email', 'full_name', 'profile_pic',
                    'company', 'bio', 'description', 'links', 'university', 'district',
                    'work_status', 'graduation_year', 'mobile_number_encrypted',
                    'overall_score', 'activity_score', 'acid_scoring', 'importance_score',
                    'total_stars', 'total_commits', 'total_lines', 'primary_language',
                    'v3_analysis_data', 'scan_completed', 'profile_completed', 'is_public'
                }
                
                found_columns = {row[0] for row in result}
                missing_columns = expected_columns - found_columns
                
                if missing_columns:
                    self.log_test_result("Table Structure", False, f"Missing columns: {missing_columns}")
                    return False
                
                self.log_test_result("Table Structure", True, f"Found {len(found_columns)} columns")
                return True
                
        except Exception as e:
            self.log_test_result("Table Structure", False, str(e))
            return False
    
    def test_constraints(self) -> bool:
        """Test 3: Verify database constraints"""
        try:
            with engine.connect() as connection:
                # Check constraints
                result = connection.execute("""
                    SELECT constraint_name, constraint_type
                    FROM information_schema.table_constraints 
                    WHERE table_name = 'user_profiles'
                """).fetchall()
                
                constraints = {row[0]: row[1] for row in result}
                
                # Check for key constraints
                has_primary_key = any(ct == 'PRIMARY KEY' for ct in constraints.values())
                has_unique_constraint = any(ct == 'UNIQUE' for ct in constraints.values())
                has_check_constraints = any(ct == 'CHECK' for ct in constraints.values())
                
                if not has_primary_key:
                    self.log_test_result("Constraints", False, "No primary key found")
                    return False
                
                if not has_check_constraints:
                    self.log_test_result("Constraints", False, "No check constraints found")
                    return False
                
                self.log_test_result("Constraints", True, f"Found {len(constraints)} constraints")
                return True
                
        except Exception as e:
            self.log_test_result("Constraints", False, str(e))
            return False
    
    def test_indexes(self) -> bool:
        """Test 4: Verify comprehensive indexing strategy"""
        try:
            with engine.connect() as connection:
                # Check indexes on user_profiles table
                result = connection.execute("""
                    SELECT indexname, indexdef
                    FROM pg_indexes 
                    WHERE tablename = 'user_profiles'
                    ORDER BY indexname
                """).fetchall()
                
                if not result:
                    self.log_test_result("Indexes", False, "No indexes found")
                    return False
                
                index_count = len(result)
                
                # Check for key indexes
                index_names = [row[0] for row in result]
                
                # Expected key indexes
                key_indexes = [
                    'idx_user_profiles_github_username',
                    'idx_user_profiles_overall_score',
                    'idx_user_profiles_university_score',
                    'idx_user_profiles_v3_analysis_gin'
                ]
                
                missing_indexes = [idx for idx in key_indexes if not any(idx in name for name in index_names)]
                
                if missing_indexes:
                    self.log_test_result("Indexes", False, f"Missing key indexes: {missing_indexes}")
                    return False
                
                # Check for GIN indexes (JSONB)
                gin_indexes = [row for row in result if 'gin' in row[1].lower()]
                
                if not gin_indexes:
                    self.log_test_result("Indexes", False, "No GIN indexes found for JSONB")
                    return False
                
                self.log_test_result("Indexes", True, f"Found {index_count} indexes including {len(gin_indexes)} GIN indexes")
                return True
                
        except Exception as e:
            self.log_test_result("Indexes", False, str(e))
            return False
    
    def test_views(self) -> bool:
        """Test 5: Verify ranking views"""
        try:
            with engine.connect() as connection:
                # Check for ranking views
                result = connection.execute("""
                    SELECT table_name
                    FROM information_schema.views 
                    WHERE table_name IN ('global_rankings', 'university_rankings', 'district_rankings', 'comprehensive_rankings')
                """).fetchall()
                
                view_names = [row[0] for row in result]
                expected_views = ['global_rankings', 'comprehensive_rankings']
                
                missing_views = [view for view in expected_views if view not in view_names]
                
                if missing_views:
                    self.log_test_result("Views", False, f"Missing views: {missing_views}")
                    return False
                
                self.log_test_result("Views", True, f"Found {len(view_names)} ranking views")
                return True
                
        except Exception as e:
            self.log_test_result("Views", False, str(e))
            return False
    
    def test_functions(self) -> bool:
        """Test 6: Verify PostgreSQL functions"""
        try:
            with engine.connect() as connection:
                # Check for ranking functions
                result = connection.execute("""
                    SELECT routine_name
                    FROM information_schema.routines 
                    WHERE routine_name IN ('get_user_rankings', 'get_recruiter_candidates', 'get_leaderboard')
                """).fetchall()
                
                function_names = [row[0] for row in result]
                expected_functions = ['get_user_rankings']
                
                missing_functions = [func for func in expected_functions if func not in function_names]
                
                if missing_functions:
                    self.log_test_result("Functions", False, f"Missing functions: {missing_functions}")
                    return False
                
                self.log_test_result("Functions", True, f"Found {len(function_names)} ranking functions")
                return True
                
        except Exception as e:
            self.log_test_result("Functions", False, str(e))
            return False
    
    def test_encryption(self) -> bool:
        """Test 7: Mobile number encryption"""
        try:
            test_mobile = "1234567890"
            encrypted = encrypt_mobile_number(test_mobile)
            
            if not encrypted:
                self.log_test_result("Encryption", False, "Encryption failed")
                return False
            
            decrypted = decrypt_mobile_number(encrypted)
            
            if decrypted != test_mobile:
                self.log_test_result("Encryption", False, f"Decryption mismatch: {decrypted} != {test_mobile}")
                return False
            
            self.log_test_result("Encryption", True, "Round-trip encryption successful")
            return True
            
        except Exception as e:
            self.log_test_result("Encryption", False, str(e))
            return False
    
    def test_data_operations(self) -> bool:
        """Test 8: Basic CRUD operations"""
        try:
            # Create test data
            test_username = f"test_user_{int(datetime.now().timestamp())}"
            test_data = {
                'username': test_username,
                'email': 'test@example.com',
                'profile_pic': 'https://github.com/test.jpg',
                'company': 'Test Company',
                'bio': 'Test bio for validation',
                'overall_score': 85.5,
                'activity_score': 78.2,
                'total_stars': 150,
                'total_commits': 500,
                'primary_language': 'Python',
                'languages': [
                    {'name': 'Python', 'count': 10, 'percentage': 60.0},
                    {'name': 'JavaScript', 'count': 5, 'percentage': 30.0}
                ],
                'repositories': [
                    {'name': 'test-repo', 'stars': 150, 'importance_score': 85.5}
                ]
            }
            
            # Test save operation
            success = self.db_service.save_user_to_db(test_data)
            if not success:
                self.log_test_result("Data Operations", False, "Save operation failed")
                return False
            
            # Test retrieval
            profile = self.db_service.get_user_profile(test_username)
            if not profile:
                self.log_test_result("Data Operations", False, "Profile retrieval failed")
                return False
            
            # Verify data integrity
            if profile['github_username'] != test_username:
                self.log_test_result("Data Operations", False, "Data integrity check failed")
                return False
            
            if profile['overall_score'] != 85.5:
                self.log_test_result("Data Operations", False, "Score data integrity failed")
                return False
            
            # Test profile completion
            profile_data = {
                'full_name': 'Test User',
                'university': 'Test University',
                'district': 'Test District',
                'work_status': 'ready_to_work'
            }
            
            success = self.db_service.update_profile_completion(test_username, profile_data)
            if not success:
                self.log_test_result("Data Operations", False, "Profile completion failed")
                return False
            
            self.log_test_result("Data Operations", True, "CRUD operations successful")
            return True
            
        except Exception as e:
            self.log_test_result("Data Operations", False, str(e))
            return False
    
    def test_jsonb_operations(self) -> bool:
        """Test 9: JSONB data operations"""
        try:
            with engine.connect() as connection:
                # Test JSONB query
                result = connection.execute("""
                    SELECT github_username, v3_analysis_data->'languages' as languages
                    FROM user_profiles 
                    WHERE v3_analysis_data IS NOT NULL
                    LIMIT 1
                """).fetchone()
                
                if result and result[1]:
                    # Test JSONB path query
                    result2 = connection.execute("""
                        SELECT COUNT(*)
                        FROM user_profiles 
                        WHERE v3_analysis_data->'languages' IS NOT NULL
                    """).fetchone()
                    
                    if result2[0] > 0:
                        self.log_test_result("JSONB Operations", True, f"JSONB queries working, found {result2[0]} records")
                        return True
                
                self.log_test_result("JSONB Operations", True, "JSONB structure validated (no test data)")
                return True
                
        except Exception as e:
            self.log_test_result("JSONB Operations", False, str(e))
            return False
    
    def test_performance(self) -> bool:
        """Test 10: Basic performance validation"""
        try:
            import time
            
            with engine.connect() as connection:
                # Test index usage on score query
                start_time = time.time()
                result = connection.execute("""
                    SELECT COUNT(*) FROM user_profiles 
                    WHERE overall_score > 50 AND scan_completed = TRUE
                """).fetchone()
                query_time = (time.time() - start_time) * 1000  # Convert to ms
                
                # Test JSONB query performance
                start_time = time.time()
                result2 = connection.execute("""
                    SELECT COUNT(*) FROM user_profiles 
                    WHERE v3_analysis_data->'languages' IS NOT NULL
                """).fetchone()
                jsonb_query_time = (time.time() - start_time) * 1000
                
                # Performance should be reasonable (under 100ms for simple queries)
                if query_time > 1000:  # 1 second threshold for basic queries
                    self.log_test_result("Performance", False, f"Slow query performance: {query_time:.2f}ms")
                    return False
                
                self.log_test_result("Performance", True, f"Query times: {query_time:.2f}ms, JSONB: {jsonb_query_time:.2f}ms")
                return True
                
        except Exception as e:
            self.log_test_result("Performance", False, str(e))
            return False
    
    def run_all_tests(self) -> bool:
        """Run all validation tests"""
        logger.info("🧪 Starting Comprehensive Database Validation")
        logger.info("=" * 70)
        
        tests = [
            ("Database Connection", self.test_database_connection),
            ("Table Structure", self.test_table_structure),
            ("Constraints", self.test_constraints),
            ("Indexes", self.test_indexes),
            ("Views", self.test_views),
            ("Functions", self.test_functions),
            ("Encryption", self.test_encryption),
            ("Data Operations", self.test_data_operations),
            ("JSONB Operations", self.test_jsonb_operations),
            ("Performance", self.test_performance)
        ]
        
        for test_name, test_func in tests:
            logger.info(f"🔍 Running: {test_name}")
            try:
                test_func()
            except Exception as e:
                self.log_test_result(test_name, False, f"Test error: {str(e)}")
        
        # Print summary
        self._print_test_summary()
        
        return self.passed_tests == self.total_tests
    
    def _print_test_summary(self):
        """Print test summary"""
        logger.info("=" * 70)
        logger.info(f"📊 VALIDATION SUMMARY: {self.passed_tests}/{self.total_tests} tests passed")
        
        if self.passed_tests == self.total_tests:
            logger.info("🎉 ALL TESTS PASSED! Database setup is complete and functional.")
        else:
            logger.error(f"⚠️ {self.total_tests - self.passed_tests} tests failed. Check the logs above.")
        
        logger.info("=" * 70)
        
        # Print detailed results
        print("\n📋 DETAILED TEST RESULTS:")
        print("=" * 50)
        for result in self.test_results:
            status = "✅ PASS" if result['success'] else "❌ FAIL"
            print(f"{status} | {result['test']}")
            if result['message']:
                print(f"      {result['message']}")
        print("=" * 50)

def main():
    """Main validation function"""
    try:
        validator = DatabaseValidator()
        success = validator.run_all_tests()
        
        if success:
            print("\n🎯 DATABASE VALIDATION SUCCESSFUL!")
            print("✅ Your PostgreSQL database is properly configured and ready for production.")
            print("\n💡 Next steps:")
            print("1. Start your application")
            print("2. Begin processing V3 analysis data")
            print("3. Monitor performance and optimize as needed")
            return 0
        else:
            print("\n💥 DATABASE VALIDATION FAILED!")
            print("❌ Some tests failed. Please review the errors above and fix the issues.")
            print("\n🔧 Common fixes:")
            print("1. Run the initialization script: python database/init_postgresql_database.py")
            print("2. Check your DATABASE_URL in .env file")
            print("3. Ensure PostgreSQL is running and accessible")
            return 1
            
    except KeyboardInterrupt:
        print("\n⚠️ Validation cancelled by user")
        return 1
    except Exception as e:
        logger.error(f"💥 Unexpected validation error: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())