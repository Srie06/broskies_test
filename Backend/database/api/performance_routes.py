"""
Performance Monitoring API Routes for BroskiesHub V3
Phase 6.1: Create performance dashboard data endpoints
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime

from database.services.database_service import get_db_service

logger = logging.getLogger(__name__)

# Create router for performance monitoring endpoints
performance_router = APIRouter(prefix="/api/v3/performance", tags=["Performance Monitoring"])

# Get database service
db_service = get_db_service()

@performance_router.get("/dashboard", response_model=Dict[str, Any])
async def get_performance_dashboard():
    """
    Get comprehensive performance dashboard overview
    Phase 6.1: Performance dashboard data endpoint
    """
    try:
        dashboard_data = db_service.get_performance_metrics()
        return {
            "success": True,
            "data": dashboard_data,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Performance dashboard error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get performance dashboard: {str(e)}")

@performance_router.get("/queries", response_model=Dict[str, Any])
async def get_query_performance():
    """
    Get detailed query performance metrics
    Phase 6.1: Query performance monitoring endpoint
    """
    try:
        query_data = db_service.get_query_performance()
        return {
            "success": True,
            "data": query_data,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Query performance error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get query performance: {str(e)}")

@performance_router.get("/slow-queries", response_model=Dict[str, Any])
async def get_slow_queries(
    limit: int = Query(50, ge=1, le=200, description="Number of slow queries to return")
):
    """
    Get recent slow queries with execution details
    Phase 6.1: Slow query detection endpoint
    """
    try:
        slow_queries = db_service.get_slow_queries(limit)
        return {
            "success": True,
            "data": {
                "slow_queries": slow_queries,
                "count": len(slow_queries),
                "limit": limit
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Slow queries error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get slow queries: {str(e)}")

@performance_router.get("/query-stats", response_model=Dict[str, Any])
async def get_query_statistics(
    limit: int = Query(20, ge=1, le=100, description="Number of query patterns to return")
):
    """
    Get aggregated query statistics and patterns
    Phase 6.1: Query frequency and patterns tracking
    """
    try:
        query_stats = db_service.get_query_statistics(limit)
        return {
            "success": True,
            "data": {
                "query_statistics": query_stats,
                "count": len(query_stats),
                "limit": limit
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Query statistics error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get query statistics: {str(e)}")

@performance_router.get("/optimization", response_model=Dict[str, Any])
async def get_optimization_recommendations():
    """
    Get query optimization recommendations and analysis
    Phase 6.1: Query plan analysis and optimization suggestions
    """
    try:
        recommendations = db_service.get_optimization_recommendations()
        return {
            "success": True,
            "data": recommendations,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Optimization recommendations error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get optimization recommendations: {str(e)}")

@performance_router.get("/real-time", response_model=Dict[str, Any])
async def get_real_time_metrics():
    """
    Get real-time performance metrics for live monitoring
    Phase 6.1: Real-time performance tracking
    """
    try:
        real_time_data = db_service.get_real_time_metrics()
        return {
            "success": True,
            "data": real_time_data,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Real-time metrics error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get real-time metrics: {str(e)}")

@performance_router.get("/health", response_model=Dict[str, Any])
async def get_database_health():
    """
    Get database health metrics and system information
    Phase 6.1: Database health monitoring
    """
    try:
        dashboard_data = db_service.get_performance_metrics()
        health_data = dashboard_data.get('health_indicators', {})
        
        return {
            "success": True,
            "data": {
                "health_status": health_data.get('status', 'unknown'),
                "overall_score": health_data.get('overall_score', 0),
                "response_time_score": health_data.get('response_time_score', 0),
                "slow_query_score": health_data.get('slow_query_score', 0),
                "uptime_hours": health_data.get('uptime_hours', 0),
                "alerts": dashboard_data.get('alerts', [])
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Database health error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get database health: {str(e)}")

@performance_router.post("/reset-stats", response_model=Dict[str, Any])
async def reset_performance_statistics():
    """
    Reset performance statistics and monitoring data
    Phase 6.1: Performance statistics management
    """
    try:
        db_service.reset_performance_stats()
        return {
            "success": True,
            "message": "Performance statistics reset successfully",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Reset stats error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to reset performance statistics: {str(e)}")

@performance_router.get("/export", response_model=Dict[str, Any])
async def export_performance_metrics():
    """
    Export performance metrics to file
    Phase 6.1: Performance metrics export
    """
    try:
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filepath = f"performance_metrics_{timestamp}.json"
        
        db_service.export_performance_metrics(filepath)
        
        return {
            "success": True,
            "message": f"Performance metrics exported to {filepath}",
            "filepath": filepath,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Export metrics error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to export performance metrics: {str(e)}")

@performance_router.get("/summary", response_model=Dict[str, Any])
async def get_performance_summary():
    """
    Get concise performance summary for quick monitoring
    Phase 6.1: Performance summary endpoint
    """
    try:
        dashboard_data = db_service.get_performance_metrics()
        query_perf = dashboard_data.get('query_performance', {})
        health = dashboard_data.get('health_indicators', {})
        
        return {
            "success": True,
            "data": {
                "status": health.get('status', 'unknown'),
                "overall_score": health.get('overall_score', 0),
                "total_queries": query_perf.get('total_queries', 0),
                "slow_queries": query_perf.get('slow_queries', 0),
                "avg_response_time_ms": query_perf.get('avg_response_time_ms', 0),
                "queries_per_second": query_perf.get('queries_per_second', 0),
                "monitoring_enabled": query_perf.get('monitoring_enabled', False),
                "alert_count": len(dashboard_data.get('alerts', []))
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Performance summary error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get performance summary: {str(e)}")

# Health check endpoint for monitoring systems
@performance_router.get("/ping", response_model=Dict[str, Any])
async def ping_performance_monitoring():
    """
    Simple ping endpoint for monitoring system health
    """
    return {
        "success": True,
        "message": "Performance monitoring is active",
        "timestamp": datetime.utcnow().isoformat()
    }