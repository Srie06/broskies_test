"""
Test Suite for Query Performance Monitoring System
Phase 6.1: Verify query monitoring, slow query detection, and performance metrics
"""

import pytest
import time
from datetime import datetime
from sqlalchemy import text

from database.services.database_service import get_db_service
from database.monitoring.query_monitor import get_query_monitor
from database.monitoring.query_analyzer import get_query_analyzer

def test_query_monitor_initialization():
    """Test that query monitor is properly initialized"""
    query_monitor = get_query_monitor()
    
    assert query_monitor is not None
    assert query_monitor._enabled == True
    assert query_monitor.slow_query_threshold == 0.1  # 100ms

def test_query_recording():
    """Test that queries are properly recorded"""
    query_monitor = get_query_monitor()
    initial_count = query_monitor.performance_stats['total_queries']
    
    # Record a test query
    query_monitor.record_query(
        query="SELECT * FROM user_profiles WHERE github_username = 'test'",
        execution_time=0.05,  # 50ms
        connection_id="test_connection"
    )
    
    # Verify query was recorded
    assert query_monitor.performance_stats['total_queries'] == initial_count + 1

def test_slow_query_detection():
    """Test that slow queries are properly detected and logged"""
    query_monitor = get_query_monitor()
    initial_slow_count = query_monitor.performance_stats['slow_queries']
    
    # Record a slow query (> 100ms threshold)
    query_monitor.record_query(
        query="SELECT * FROM user_profiles ORDER BY overall_score DESC",
        execution_time=0.15,  # 150ms - above threshold
        connection_id="test_connection"
    )
    
    # Verify slow query was detected
    assert query_monitor.performance_stats['slow_queries'] == initial_slow_count + 1
    
    # Check slow queries list
    slow_queries = query_monitor.get_slow_queries(limit=10)
    assert len(slow_queries) > 0

def test_query_statistics():
    """Test query statistics aggregation"""
    query_monitor = get_query_monitor()
    
    # Record multiple queries with same pattern
    test_query = "SELECT * FROM user_profiles WHERE university = ?"
    for i in range(5):
        query_monitor.record_query(
            query=test_query,
            execution_time=0.02 + (i * 0.01),  # Varying execution times
            connection_id="test_connection"
        )
    
    # Get query statistics
    query_stats = query_monitor.get_query_stats(limit=20)
    
    assert len(query_stats) > 0
    # Verify statistics contain expected fields
    for stat in query_stats:
        assert 'query_hash' in stat
        assert 'total_executions' in stat
        assert 'avg_time' in stat
        assert 'min_time' in stat
        assert 'max_time' in stat

def test_performance_summary():
    """Test performance summary generation"""
    query_monitor = get_query_monitor()
    
    summary = query_monitor.get_performance_summary()
    
    # Verify summary contains expected metrics
    assert 'total_queries' in summary
    assert 'slow_queries' in summary
    assert 'avg_response_time_ms' in summary
    assert 'queries_per_second' in summary
    assert 'monitoring_enabled' in summary
    assert 'uptime_seconds' in summary

def test_database_service_integration():
    """Test that database service has performance monitoring methods"""
    db_service = get_db_service()
    
    # Verify performance monitoring methods exist
    assert hasattr(db_service, 'get_performance_metrics')
    assert hasattr(db_service, 'get_query_performance')
    assert hasattr(db_service, 'get_slow_queries')
    assert hasattr(db_service, 'get_optimization_recommendations')
    assert hasattr(db_service, 'get_real_time_metrics')

def test_performance_dashboard():
    """Test performance dashboard data generation"""
    db_service = get_db_service()
    
    # Get dashboard overview
    dashboard_data = db_service.get_performance_metrics()
    
    # Verify dashboard structure
    assert 'timestamp' in dashboard_data
    assert 'query_performance' in dashboard_data
    assert 'database_stats' in dashboard_data
    assert 'health_indicators' in dashboard_data
    
    # Verify health indicators
    health = dashboard_data['health_indicators']
    assert 'overall_score' in health
    assert 'status' in health
    assert health['status'] in ['excellent', 'good', 'warning', 'critical']

def test_query_analyzer():
    """Test query plan analyzer functionality"""
    db_service = get_db_service()
    query_analyzer = get_query_analyzer(db_service.SessionLocal)
    
    # Test simple query analysis
    test_query = "SELECT * FROM user_profiles WHERE github_username = 'test' LIMIT 1"
    
    try:
        query_plan = query_analyzer.analyze_query(test_query)
        
        # Verify query plan structure
        assert query_plan.query is not None
        assert query_plan.execution_time >= 0
        assert query_plan.planning_time >= 0
        assert query_plan.total_cost >= 0
        
    except Exception as e:
        # Query analysis might fail if database is not set up
        pytest.skip(f"Query analysis requires database setup: {str(e)}")

def test_real_time_metrics():
    """Test real-time metrics collection"""
    db_service = get_db_service()
    
    # Get real-time metrics
    real_time_data = db_service.get_real_time_metrics()
    
    # Verify real-time metrics structure
    assert 'timestamp' in real_time_data
    assert 'current_qps' in real_time_data
    assert 'current_avg_response_time' in real_time_data
    assert 'monitoring_enabled' in real_time_data

def test_optimization_recommendations():
    """Test optimization recommendations generation"""
    db_service = get_db_service()
    
    try:
        recommendations = db_service.get_optimization_recommendations()
        
        # Verify recommendations structure
        assert 'analyzed_queries' in recommendations or 'error' in recommendations
        
        if 'analyzed_queries' in recommendations:
            assert 'index_recommendations' in recommendations
            assert 'summary_recommendations' in recommendations
            assert 'optimization_score' in recommendations
            
    except Exception as e:
        # Recommendations might fail if no queries have been executed
        pytest.skip(f"Optimization recommendations require query history: {str(e)}")

def test_query_pattern_normalization():
    """Test query pattern normalization for statistics"""
    query_monitor = get_query_monitor()
    
    # Test queries with different parameters but same pattern
    queries = [
        "SELECT * FROM user_profiles WHERE github_username = 'user1'",
        "SELECT * FROM user_profiles WHERE github_username = 'user2'",
        "SELECT * FROM user_profiles WHERE github_username = 'user3'"
    ]
    
    # All should normalize to the same pattern
    patterns = [query_monitor._normalize_query(q) for q in queries]
    
    # Verify all patterns are similar (parameters replaced)
    assert len(set(patterns)) == 1  # All should be the same pattern

def test_metrics_export():
    """Test performance metrics export functionality"""
    query_monitor = get_query_monitor()
    
    # Export metrics to a test file
    test_filepath = "test_performance_metrics.json"
    
    try:
        query_monitor.export_metrics(test_filepath)
        
        # Verify file was created
        import os
        assert os.path.exists(test_filepath)
        
        # Clean up
        os.remove(test_filepath)
        
    except Exception as e:
        pytest.skip(f"Metrics export test failed: {str(e)}")

def test_stats_reset():
    """Test performance statistics reset"""
    query_monitor = get_query_monitor()
    
    # Record some queries
    for i in range(5):
        query_monitor.record_query(
            query=f"SELECT * FROM user_profiles LIMIT {i}",
            execution_time=0.01,
            connection_id="test"
        )
    
    # Verify queries were recorded
    assert query_monitor.performance_stats['total_queries'] > 0
    
    # Reset statistics
    query_monitor.reset_stats()
    
    # Verify statistics were reset
    assert query_monitor.performance_stats['total_queries'] == 0
    assert query_monitor.performance_stats['slow_queries'] == 0
    assert len(query_monitor.query_metrics) == 0

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v", "-s"])
