"""
Test script to verify PostgreSQL JSONB integration setup
Tests database connection, models, and basic operations
"""

import os
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.append(str(backend_path))

import logging
from datetime import datetime, date
from database.config import test_connection, get_database_stats
from database.services.database_service import DatabaseService
from database.utils.encryption import encrypt_mobile_number, decrypt_mobile_number

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_database_connection():
    """Test basic database connection"""
    print("🔌 Testing database connection...")
    success, message = test_connection()
    if success:
        print(f"✅ Connection successful")
        print(f"   PostgreSQL Version: {message}")
        return True
    else:
        print(f"❌ Connection failed: {message}")
        return False

def test_encryption():
    """Test encryption functionality"""
    print("🔐 Testing encryption...")
    
    test_mobile = "1234567890"
    encrypted = encrypt_mobile_number(test_mobile)
    
    if encrypted:
        print(f"✅ Encryption successful")
        decrypted = decrypt_mobile_number(encrypted)
        
        if decrypted == test_mobile:
            print(f"✅ Decryption successful")
            return True
        else:
            print(f"❌ Decryption failed: {decrypted} != {test_mobile}")
            return False
    else:
        print("❌ Encryption failed")
        return False

def test_database_service():
    """Test database service operations"""
    print("🛠️ Testing database service...")
    
    db_service = DatabaseService()
    
    # Test connection through service
    success, message = db_service.test_connection()
    if not success:
        print(f"❌ Service connection failed: {message}")
        return False
    
    print("✅ Database service connection successful")
    
    # Test sample V3 analysis data save
    sample_analysis = {
        'username': 'test_user_' + str(int(datetime.now().timestamp())),
        'email': 'test@example.com',
        'profile_pic': 'https://github.com/test.jpg',
        'company': 'Test Company',
        'bio': 'Test bio',
        'description': 'Test description',
        'overall_score': 85.5,
        'activity_score': 78.2,
        'acid_scoring': 92.1,
        'total_stars': 150,
        'total_commits': 500,
        'total_lines': 25000,
        'language_count': 5,
        'primary_language': 'Python',
        'followers': 100,
        'following': 50,
        'public_repos': 25,
        'languages': [
            {
                'name': 'Python',
                'count': 15,
                'percentage': 60.0,
                'total_lines': 15000,
                'used_in_repo_count': 15
            },
            {
                'name': 'JavaScript',
                'count': 8,
                'percentage': 32.0,
                'total_lines': 8000,
                'used_in_repo_count': 8
            }
        ],
        'repositories': [
            {
                'name': 'awesome-project',
                'description': 'An awesome test project',
                'language': 'Python',
                'stars': 150,
                'forks': 25,
                'importance_score': 85.5,
                'importance_category': 'flagship'
            }
        ],
        'code_metrics': {
            'total_lines': 25000,
            'total_files': 150,
            'complexity_score': 78.5
        }
    }
    
    # Test save operation
    if db_service.save_user_to_db(sample_analysis):
        print("✅ Sample data save successful")
        
        # Test retrieval
        profile = db_service.get_user_profile(sample_analysis['username'])
        if profile:
            print("✅ Profile retrieval successful")
            print(f"   Username: {profile['github_username']}")
            print(f"   Overall Score: {profile['overall_score']}")
            print(f"   Primary Language: {profile['primary_language']}")
            return True
        else:
            print("❌ Profile retrieval failed")
            return False
    else:
        print("❌ Sample data save failed")
        return False

def test_database_stats():
    """Test database statistics"""
    print("📊 Testing database statistics...")
    
    stats = get_database_stats()
    if stats:
        print("✅ Database stats retrieved successfully")
        for key, value in stats.items():
            print(f"   {key}: {value}")
        return True
    else:
        print("❌ Database stats retrieval failed")
        return False

def main():
    """Run all tests"""
    print("🧪 BroskiesHub V3 Database Setup Test Suite")
    print("=" * 50)
    
    tests = [
        ("Database Connection", test_database_connection),
        ("Encryption", test_encryption),
        ("Database Service", test_database_service),
        ("Database Statistics", test_database_stats)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name} test...")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} test PASSED")
            else:
                print(f"❌ {test_name} test FAILED")
        except Exception as e:
            print(f"💥 {test_name} test ERROR: {str(e)}")
    
    print("\n" + "=" * 50)
    print(f"📋 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Database setup is working correctly.")
        return True
    else:
        print("⚠️ Some tests failed. Check the output above for details.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)