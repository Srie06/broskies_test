"""
Property Test for JSONB Data Integrity - Phase 2.3
Tests JSONB structure preservation and queryability
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent.parent
sys.path.append(str(backend_path))

import pytest
import json
from database.services.database_service import get_db_service
from database.models.user_profile import UserProfile
from sqlalchemy import text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TestJSONBDataIntegrity:
    """Property 3: JSONB Data Integrity Tests"""
    
    @pytest.fixture
    def db_service(self):
        """Get database service for testing"""
        return get_db_service()
    
    @pytest.fixture
    def sample_v3_data(self):
        """Sample V3 analysis data with comprehensive JSONB structure"""
        return {
            'username': 'test_jsonb_user',
            'email': 'test@jsonb.com',
            'overall_score': 85.5,
            'primary_language': 'Python',
            'total_stars': 150,
            'total_commits': 500,
            
            # Complex JSONB structure
            'languages': [
                {
                    'name': 'Python',
                    'count': 15,
                    'percentage': 60.0,
                    'total_lines': 25000,
                    'used_in_repo_count': 15
                },
                {
                    'name': 'JavaScript',
                    'count': 8,
                    'percentage': 32.0,
                    'total_lines': 13000,
                    'used_in_repo_count': 8
                }
            ],
            
            'repositories': [
                {
                    'name': 'awesome-project',
                    'description': 'Test project',
                    'language': 'Python',
                    'stars': 150,
                    'forks': 25,
                    'importance_score': 85.5,
                    'importance_category': 'flagship',
                    'complexity_analysis': {
                        'files_analyzed': 45,
                        'total_lines': 8500,
                        'cyclomatic_complexity': 12.5
                    }
                }
            ],
            
            'code_metrics': {
                'total_lines': 38000,
                'total_files': 150,
                'complexity_score': 78.5,
                'documentation_ratio': 0.65,
                'test_coverage': 0.82
            },
            
            'categories': {
                'flagship': 3,
                'significant': 8,
                'supporting': 12
            },
            
            'discovery_insights': {
                'total_repositories': 23,
                'language_distribution': {
                    'Python': 15,
                    'JavaScript': 8
                },
                'popularity_stats': {
                    'total_stars': 450,
                    'total_forks': 125
                }
            },
            
            'detailed_analysis': {
                'successful_analyses': 21,
                'success_rate': 91.3,
                'processing_time_minutes': 4.2
            },
            
            'github_profile': {
                'created_at': '2020-03-15T08:20:00Z',
                'contributions_last_year': 1250
            },
            
            'ranking_context': {
                'global_percentile': 85.5,
                'university_rank': 12,
                'district_rank': 5
            }
        }
    
    def test_jsonb_structure_preservation(self, db_service, sample_v3_data):
        """Test that JSONB structure is preserved across save/load cycles"""
        # Save data
        success = db_service.save_user_to_db(sample_v3_data)
        assert success, "Failed to save V3 data"
        
        # Retrieve data
        profile = db_service.get_user_profile(sample_v3_data['username'], include_sensitive=True)
        assert profile is not None, "Failed to retrieve profile"
        
        # Verify JSONB structure preservation
        v3_data = profile['v3_analysis_data']
        assert v3_data is not None, "JSONB data is missing"
        
        # Test all major JSONB keys exist
        expected_keys = ['languages', 'repositories', 'code_metrics', 'categories', 
                        'discovery_insights', 'detailed_analysis', 'github_profile', 'ranking_context']
        
        for key in expected_keys:
            assert key in v3_data, f"Missing JSONB key: {key}"
        
        # Test nested structure preservation
        assert len(v3_data['languages']) == 2, "Languages array not preserved"
        assert len(v3_data['repositories']) == 1, "Repositories array not preserved"
        
        # Test deep nested structure
        repo = v3_data['repositories'][0]
        assert 'complexity_analysis' in repo, "Nested complexity_analysis missing"
        assert repo['complexity_analysis']['cyclomatic_complexity'] == 12.5, "Deep nested value not preserved"
        
        logger.info("✅ JSONB structure preservation test passed")
    
    def test_jsonb_path_queries(self, db_service, sample_v3_data):
        """Test that JSONB paths are queryable using PostgreSQL operators"""
        # Save data first
        db_service.save_user_to_db(sample_v3_data)
        
        with db_service.SessionLocal() as session:
            # Test JSONB path queries
            
            # Query languages array
            result = session.execute(text("""
                SELECT v3_analysis_data->'languages' as languages
                FROM user_profiles 
                WHERE github_username = :username
            """), {"username": sample_v3_data['username']}).fetchone()
            
            assert result is not None, "JSONB path query failed"
            languages = result.languages
            assert len(languages) == 2, "Languages array query failed"
            
            # Query nested object
            result = session.execute(text("""
                SELECT v3_analysis_data->'code_metrics'->>'total_lines' as total_lines
                FROM user_profiles 
                WHERE github_username = :username
            """), {"username": sample_v3_data['username']}).fetchone()
            
            assert result.total_lines == '38000', "Nested object query failed"
            
            # Query array element
            result = session.execute(text("""
                SELECT v3_analysis_data->'languages'->0->>'name' as first_language
                FROM user_profiles 
                WHERE github_username = :username
            """), {"username": sample_v3_data['username']}).fetchone()
            
            assert result.first_language == 'Python', "Array element query failed"
            
            logger.info("✅ JSONB path queries test passed")
    
    def test_gin_index_queries(self, db_service, sample_v3_data):
        """Test that GIN indexes work correctly for JSONB queries"""
        # Save data first
        db_service.save_user_to_db(sample_v3_data)
        
        with db_service.SessionLocal() as session:
            # Test GIN index containment queries
            
            # Test @> operator (contains)
            result = session.execute(text("""
                SELECT github_username
                FROM user_profiles 
                WHERE v3_analysis_data @> '{"primary_language": "Python"}'
            """)).fetchall()
            
            # Should find our user since the data contains primary_language
            usernames = [row.github_username for row in result]
            assert sample_v3_data['username'] in usernames, "GIN index @> query failed"
            
            # Test ? operator (key exists)
            result = session.execute(text("""
                SELECT github_username
                FROM user_profiles 
                WHERE v3_analysis_data ? 'languages'
            """)).fetchall()
            
            usernames = [row.github_username for row in result]
            assert sample_v3_data['username'] in usernames, "GIN index ? query failed"
            
            # Test ?& operator (all keys exist)
            result = session.execute(text("""
                SELECT github_username
                FROM user_profiles 
                WHERE v3_analysis_data ?& array['languages', 'repositories', 'code_metrics']
            """)).fetchall()
            
            usernames = [row.github_username for row in result]
            assert sample_v3_data['username'] in usernames, "GIN index ?& query failed"
            
            logger.info("✅ GIN index queries test passed")
    
    def test_jsonb_data_types_preservation(self, db_service, sample_v3_data):
        """Test that different data types in JSONB are preserved correctly"""
        # Save data first
        db_service.save_user_to_db(sample_v3_data)
        
        profile = db_service.get_user_profile(sample_v3_data['username'], include_sensitive=True)
        v3_data = profile['v3_analysis_data']
        
        # Test integer preservation
        assert isinstance(v3_data['categories']['flagship'], int), "Integer not preserved in JSONB"
        assert v3_data['categories']['flagship'] == 3, "Integer value not preserved"
        
        # Test float preservation
        assert isinstance(v3_data['languages'][0]['percentage'], float), "Float not preserved in JSONB"
        assert v3_data['languages'][0]['percentage'] == 60.0, "Float value not preserved"
        
        # Test string preservation
        assert isinstance(v3_data['languages'][0]['name'], str), "String not preserved in JSONB"
        assert v3_data['languages'][0]['name'] == 'Python', "String value not preserved"
        
        # Test nested object preservation
        complexity = v3_data['repositories'][0]['complexity_analysis']
        assert isinstance(complexity['cyclomatic_complexity'], float), "Nested float not preserved"
        assert complexity['cyclomatic_complexity'] == 12.5, "Nested float value not preserved"
        
        logger.info("✅ JSONB data types preservation test passed")
    
    def test_jsonb_update_preservation(self, db_service, sample_v3_data):
        """Test that JSONB data is preserved during profile updates"""
        # Save initial data
        db_service.save_user_to_db(sample_v3_data)
        
        # Update profile completion (should preserve JSONB)
        profile_data = {
            'full_name': 'Test User',
            'university': 'Test University',
            'district': 'Test District'
        }
        
        success = db_service.update_profile_completion(sample_v3_data['username'], profile_data)
        assert success, "Profile completion update failed"
        
        # Verify JSONB data is still intact
        profile = db_service.get_user_profile(sample_v3_data['username'], include_sensitive=True)
        v3_data = profile['v3_analysis_data']
        
        # Check that JSONB structure is still complete
        assert len(v3_data['languages']) == 2, "JSONB languages lost during profile update"
        assert len(v3_data['repositories']) == 1, "JSONB repositories lost during profile update"
        assert v3_data['code_metrics']['total_lines'] == 38000, "JSONB code_metrics lost during profile update"
        
        # Check that profile fields were updated
        assert profile['full_name'] == 'Test User', "Profile update didn't work"
        assert profile['university'] == 'Test University', "University update didn't work"
        
        logger.info("✅ JSONB update preservation test passed")
    
    def cleanup_test_data(self, db_service, username):
        """Clean up test data"""
        try:
            with db_service.SessionLocal() as session:
                user = session.query(UserProfile).filter_by(github_username=username).first()
                if user:
                    session.delete(user)
                    session.commit()
        except Exception as e:
            logger.warning(f"Cleanup failed: {str(e)}")

def run_jsonb_integrity_tests():
    """Run all JSONB integrity tests"""
    print("🧪 Running JSONB Data Integrity Tests (Property 3)")
    print("=" * 60)
    
    try:
        db = get_db_service()
        
        # Test connection
        success, message = db.test_connection()
        if not success:
            print(f"❌ Database connection failed: {message}")
            return False
        
        print(f"✅ Connected to: {message}")
        
        # Create test instance
        test_instance = TestJSONBDataIntegrity()
        
        # Sample data
        sample_data = {
            'username': 'test_jsonb_integrity',
            'email': 'test@jsonb.com',
            'overall_score': 85.5,
            'primary_language': 'Python',
            'total_stars': 150,
            'total_commits': 500,
            'languages': [
                {'name': 'Python', 'count': 15, 'percentage': 60.0, 'total_lines': 25000, 'used_in_repo_count': 15},
                {'name': 'JavaScript', 'count': 8, 'percentage': 32.0, 'total_lines': 13000, 'used_in_repo_count': 8}
            ],
            'repositories': [
                {
                    'name': 'test-project',
                    'description': 'Test project',
                    'language': 'Python',
                    'stars': 150,
                    'forks': 25,
                    'importance_score': 85.5,
                    'importance_category': 'flagship',
                    'complexity_analysis': {'files_analyzed': 45, 'total_lines': 8500, 'cyclomatic_complexity': 12.5}
                }
            ],
            'code_metrics': {'total_lines': 38000, 'total_files': 150, 'complexity_score': 78.5},
            'categories': {'flagship': 3, 'significant': 8, 'supporting': 12},
            'discovery_insights': {'total_repositories': 23, 'language_distribution': {'Python': 15, 'JavaScript': 8}},
            'detailed_analysis': {'successful_analyses': 21, 'success_rate': 91.3, 'processing_time_minutes': 4.2},
            'github_profile': {'created_at': '2020-03-15T08:20:00Z', 'contributions_last_year': 1250},
            'ranking_context': {'global_percentile': 85.5, 'university_rank': 12, 'district_rank': 5}
        }
        
        # Run tests
        tests = [
            ("JSONB Structure Preservation", lambda: test_instance.test_jsonb_structure_preservation(db, sample_data)),
            ("JSONB Path Queries", lambda: test_instance.test_jsonb_path_queries(db, sample_data)),
            ("GIN Index Queries", lambda: test_instance.test_gin_index_queries(db, sample_data)),
            ("JSONB Data Types Preservation", lambda: test_instance.test_jsonb_data_types_preservation(db, sample_data)),
            ("JSONB Update Preservation", lambda: test_instance.test_jsonb_update_preservation(db, sample_data))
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
            finally:
                # Cleanup
                test_instance.cleanup_test_data(db, sample_data['username'])
        
        print(f"\n📊 Results: {passed}/{len(tests)} tests passed")
        
        if passed == len(tests):
            print("🎉 All JSONB Data Integrity tests PASSED!")
            return True
        else:
            print("⚠️ Some JSONB tests failed")
            return False
            
    except Exception as e:
        print(f"💥 Test suite error: {str(e)}")
        return False

if __name__ == "__main__":
    success = run_jsonb_integrity_tests()
    sys.exit(0 if success else 1)