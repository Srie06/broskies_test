#!/usr/bin/env python3
"""
Comprehensive Test Runner for PostgreSQL JSONB Integration
Runs all property-based tests for the database system
"""

import sys
from pathlib import Path
import time

# Add backend to path
backend_path = Path(__file__).parent.parent.parent
sys.path.append(str(backend_path))

from test_jsonb_integrity import run_jsonb_integrity_tests
from test_upsert_atomicity import run_upsert_atomicity_tests
from test_ranking_performance import run_ranking_performance_tests

def run_all_database_tests():
    """Run all database property tests"""
    print("🧪 BroskiesHub V3 PostgreSQL JSONB Integration - Complete Test Suite")
    print("=" * 80)
    print("Running all property-based tests for database system validation")
    print()
    
    start_time = time.time()
    
    # Test suite configuration
    test_suites = [
        {
            'name': 'JSONB Data Integrity Tests (Property 3)',
            'description': 'Tests JSONB structure preservation and queryability',
            'function': run_jsonb_integrity_tests,
            'critical': True
        },
        {
            'name': 'Upsert Atomicity & Profile Preservation Tests (Properties 1 & 2)',
            'description': 'Tests concurrent operations and profile data preservation',
            'function': run_upsert_atomicity_tests,
            'critical': True
        },
        {
            'name': 'Ranking Query Performance Tests (Property 4)',
            'description': 'Tests ranking query performance under load',
            'function': run_ranking_performance_tests,
            'critical': False  # Performance tests are important but not critical for functionality
        }
    ]
    
    # Run all test suites
    results = []
    
    for i, suite in enumerate(test_suites, 1):
        print(f"\n{'='*20} Test Suite {i}/{len(test_suites)} {'='*20}")
        print(f"📋 {suite['name']}")
        print(f"📝 {suite['description']}")
        print(f"🔥 Critical: {'Yes' if suite['critical'] else 'No'}")
        print()
        
        suite_start_time = time.time()
        
        try:
            success = suite['function']()
            suite_end_time = time.time()
            suite_duration = suite_end_time - suite_start_time
            
            results.append({
                'name': suite['name'],
                'success': success,
                'duration': suite_duration,
                'critical': suite['critical']
            })
            
            if success:
                print(f"✅ {suite['name']} COMPLETED SUCCESSFULLY ({suite_duration:.1f}s)")
            else:
                print(f"❌ {suite['name']} FAILED ({suite_duration:.1f}s)")
                
        except Exception as e:
            suite_end_time = time.time()
            suite_duration = suite_end_time - suite_start_time
            
            results.append({
                'name': suite['name'],
                'success': False,
                'duration': suite_duration,
                'critical': suite['critical'],
                'error': str(e)
            })
            
            print(f"💥 {suite['name']} CRASHED ({suite_duration:.1f}s): {str(e)}")
    
    # Generate final report
    end_time = time.time()
    total_duration = end_time - start_time
    
    print("\n" + "="*80)
    print("📊 FINAL TEST RESULTS")
    print("="*80)
    
    passed_tests = [r for r in results if r['success']]
    failed_tests = [r for r in results if not r['success']]
    critical_failures = [r for r in failed_tests if r['critical']]
    
    print(f"⏱️  Total Duration: {total_duration:.1f} seconds")
    print(f"📈 Test Suites: {len(passed_tests)}/{len(results)} passed")
    print()
    
    # Detailed results
    for result in results:
        status = "✅ PASS" if result['success'] else "❌ FAIL"
        critical = "🔥" if result['critical'] else "📊"
        duration = f"{result['duration']:.1f}s"
        
        print(f"{status} {critical} {result['name']} ({duration})")
        
        if not result['success'] and 'error' in result:
            print(f"    💥 Error: {result['error']}")
    
    print()
    
    # Overall assessment
    if len(passed_tests) == len(results):
        print("🎉 ALL TESTS PASSED! Database system is fully validated and ready for production.")
        print()
        print("✅ JSONB data integrity verified")
        print("✅ Upsert atomicity and profile preservation confirmed")
        print("✅ Ranking query performance meets targets")
        print("✅ System ready for BroskiesHub V3 production deployment")
        return True
        
    elif len(critical_failures) == 0:
        print("⚠️  PARTIAL SUCCESS: All critical tests passed, some non-critical tests failed.")
        print()
        print("✅ Core functionality verified and ready for production")
        print("⚠️  Performance optimizations may be needed")
        print("🚀 System ready for BroskiesHub V3 deployment with monitoring")
        return True
        
    else:
        print("❌ CRITICAL FAILURES DETECTED: Database system has serious issues.")
        print()
        print("💥 Critical test failures:")
        for failure in critical_failures:
            print(f"   - {failure['name']}")
        print()
        print("🚫 System NOT ready for production deployment")
        print("🔧 Fix critical issues before proceeding")
        return False

def main():
    """Main test runner"""
    try:
        success = run_all_database_tests()
        
        if success:
            print("\n🏆 Database system validation COMPLETE!")
            print("🚀 Ready to power BroskiesHub V3!")
        else:
            print("\n🚨 Database system validation FAILED!")
            print("🔧 Please fix issues before deployment!")
        
        return success
        
    except KeyboardInterrupt:
        print("\n⏹️  Test execution interrupted by user")
        return False
    except Exception as e:
        print(f"\n💥 Test runner crashed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)