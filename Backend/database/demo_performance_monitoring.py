#!/usr/bin/env python3
"""
Performance Monitoring Demo for BroskiesHub V3
Phase 6.1: Demonstrates query performance monitoring capabilities
"""

import sys
import time
import json
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.append(str(backend_path))

from database.services.database_service import get_db_service
from database.monitoring.query_monitor import get_query_monitor

def demo_performance_monitoring():
    """Demonstrate performance monitoring capabilities"""
    print("🚀 BroskiesHub V3 Performance Monitoring Demo")
    print("=" * 60)
    
    # Get services
    db_service = get_db_service()
    query_monitor = get_query_monitor()
    
    # Test database connection
    print("🔌 Testing database connection...")
    success, message = db_service.test_connection()
    if success:
        print(f"✅ Connected: {message}")
    else:
        print(f"❌ Connection failed: {message}")
        return
    
    print("\n📊 Current Performance Summary:")
    print("-" * 40)
    
    # Get initial performance summary
    summary = query_monitor.get_performance_summary()
    print(f"Total Queries: {summary['total_queries']}")
    print(f"Slow Queries: {summary['slow_queries']}")
    print(f"Average Response Time: {summary['avg_response_time_ms']:.1f}ms")
    print(f"Queries Per Second: {summary['queries_per_second']:.2f}")
    print(f"Monitoring Enabled: {summary['monitoring_enabled']}")
    
    # Simulate some database operations
    print("\n🔄 Simulating database operations...")
    print("-" * 40)
    
    # Fast queries
    print("Executing fast queries...")
    for i in range(10):
        try:
            stats = db_service.get_database_stats()
            time.sleep(0.01)  # Small delay
        except Exception as e:
            print(f"Query {i+1} failed: {str(e)}")
    
    # Slow queries (simulate with sleep)
    print("Executing slow queries...")
    for i in range(3):
        query_monitor.record_query(
            query=f"SELECT * FROM user_profiles WHERE overall_score > {i*10} ORDER BY overall_score DESC",
            execution_time=0.15 + (i * 0.05),  # 150ms, 200ms, 250ms
            connection_id=f"demo_connection_{i}"
        )
    
    # Get updated performance summary
    print("\n📈 Updated Performance Summary:")
    print("-" * 40)
    
    updated_summary = query_monitor.get_performance_summary()
    print(f"Total Queries: {updated_summary['total_queries']}")
    print(f"Slow Queries: {updated_summary['slow_queries']}")
    print(f"Average Response Time: {updated_summary['avg_response_time_ms']:.1f}ms")
    print(f"Slow Query Percentage: {updated_summary['slow_query_percentage']:.1f}%")
    
    # Show slow queries
    print("\n🐌 Recent Slow Queries:")
    print("-" * 40)
    
    slow_queries = query_monitor.get_slow_queries(limit=5)
    for i, slow_query in enumerate(slow_queries, 1):
        print(f"{i}. {slow_query['execution_time']:.3f}s - {slow_query['query_text'][:60]}...")
    
    # Show query statistics
    print("\n📊 Query Statistics:")
    print("-" * 40)
    
    query_stats = query_monitor.get_query_stats(limit=5)
    for i, stat in enumerate(query_stats, 1):
        print(f"{i}. Pattern: {stat['query_pattern'][:50]}...")
        print(f"   Executions: {stat['total_executions']}, Avg Time: {stat['avg_time']:.3f}s")
    
    # Get performance dashboard data
    print("\n🎛️ Performance Dashboard Data:")
    print("-" * 40)
    
    try:
        dashboard_data = db_service.get_performance_metrics()
        health = dashboard_data.get('health_indicators', {})
        
        print(f"Health Status: {health.get('status', 'unknown')}")
        print(f"Overall Score: {health.get('overall_score', 0):.1f}/100")
        print(f"Response Time Score: {health.get('response_time_score', 0):.1f}/100")
        print(f"Slow Query Score: {health.get('slow_query_score', 0):.1f}/100")
        
        # Show alerts
        alerts = dashboard_data.get('alerts', [])
        if alerts:
            print(f"\n⚠️ Performance Alerts ({len(alerts)}):")
            for alert in alerts:
                print(f"   {alert['type'].upper()}: {alert['message']}")
        else:
            print("\n✅ No performance alerts")
            
    except Exception as e:
        print(f"❌ Dashboard data error: {str(e)}")
    
    # Get optimization recommendations
    print("\n🔧 Optimization Recommendations:")
    print("-" * 40)
    
    try:
        recommendations = db_service.get_optimization_recommendations()
        
        if 'summary_recommendations' in recommendations:
            for rec in recommendations['summary_recommendations']:
                print(f"   • {rec}")
        
        optimization_score = recommendations.get('optimization_score', 100)
        print(f"\nOptimization Score: {optimization_score}/100")
        
    except Exception as e:
        print(f"❌ Recommendations error: {str(e)}")
    
    # Export metrics
    print("\n💾 Exporting Performance Metrics:")
    print("-" * 40)
    
    try:
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        export_file = f"demo_performance_metrics_{timestamp}.json"
        
        query_monitor.export_metrics(export_file)
        print(f"✅ Metrics exported to: {export_file}")
        
    except Exception as e:
        print(f"❌ Export error: {str(e)}")
    
    print("\n🎉 Performance Monitoring Demo Complete!")
    print("=" * 60)
    
    # Show API endpoints
    print("\n🌐 Available API Endpoints:")
    print("-" * 40)
    endpoints = [
        "GET /api/v3/database/performance/dashboard",
        "GET /api/v3/database/performance/queries",
        "GET /api/v3/database/performance/slow-queries",
        "GET /api/v3/database/performance/query-stats",
        "GET /api/v3/database/performance/optimization",
        "GET /api/v3/database/performance/real-time",
        "GET /api/v3/database/performance/health",
        "GET /api/v3/database/performance/summary",
        "POST /api/v3/database/performance/reset-stats",
        "GET /api/v3/database/performance/export"
    ]
    
    for endpoint in endpoints:
        print(f"   • {endpoint}")
    
    print(f"\n💡 Try these endpoints with your FastAPI server running!")

if __name__ == "__main__":
    try:
        demo_performance_monitoring()
    except KeyboardInterrupt:
        print("\n⏹️ Demo interrupted by user")
    except Exception as e:
        print(f"\n💥 Demo error: {str(e)}")
        import traceback
        traceback.print_exc()