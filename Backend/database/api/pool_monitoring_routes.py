"""
Connection Pool Monitoring API Routes for BroskiesHub V3
Phase 6.2: API endpoints for connection pool monitoring and optimization
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime

from database.services.database_service import get_db_service

logger = logging.getLogger(__name__)

# Create router for connection pool monitoring endpoints
pool_router = APIRouter(prefix="/api/v3/pool", tags=["Connection Pool Monitoring"])

# Get database service
db_service = get_db_service()

@pool_router.get("/status", response_model=Dict[str, Any])
async def get_pool_status():
    """
    Get current connection pool status
    Phase 6.2: Connection pool status endpoint
    """
    try:
        pool_status = db_service.get_connection_pool_status()
        return {
            "success": True,
            "data": pool_status,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Pool status error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get pool status: {str(e)}")

@pool_router.get("/statistics", response_model=Dict[str, Any])
async def get_pool_statistics():
    """
    Get comprehensive connection pool statistics
    Phase 6.2: Pool usage analytics endpoint
    """
    try:
        pool_stats = db_service.get_connection_pool_statistics()
        return {
            "success": True,
            "data": pool_stats,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Pool statistics error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get pool statistics: {str(e)}")

@pool_router.get("/health", response_model=Dict[str, Any])
async def get_pool_health():
    """
    Get connection pool health analysis
    Phase 6.2: Connection health monitoring endpoint
    """
    try:
        pool_health = db_service.get_connection_pool_health()
        return {
            "success": True,
            "data": pool_health,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Pool health error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get pool health: {str(e)}")

@pool_router.get("/leaks", response_model=Dict[str, Any])
async def detect_connection_leaks():
    """
    Detect potential connection leaks
    Phase 6.2: Connection leak detection endpoint
    """
    try:
        leaks = db_service.detect_connection_leaks()
        return {
            "success": True,
            "data": {
                "potential_leaks": leaks,
                "leak_count": len(leaks),
                "has_leaks": len(leaks) > 0
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Leak detection error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to detect leaks: {str(e)}")

@pool_router.get("/optimization", response_model=Dict[str, Any])
async def get_pool_optimization_recommendations():
    """
    Get connection pool optimization recommendations
    Phase 6.2: Pool optimization recommendations endpoint
    """
    try:
        recommendations = db_service.get_pool_optimization_recommendations()
        return {
            "success": True,
            "data": recommendations,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Pool optimization error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get optimization recommendations: {str(e)}")

@pool_router.post("/load-test", response_model=Dict[str, Any])
async def run_pool_load_test(
    concurrent_connections: int = Query(20, ge=1, le=100, description="Number of concurrent connections"),
    duration: int = Query(30, ge=5, le=300, description="Test duration in seconds")
):
    """
    Run connection pool load test
    Phase 6.2: Load testing for pool optimization
    """
    try:
        logger.info(f"🧪 Starting pool load test: {concurrent_connections} connections for {duration}s")
        
        result = db_service.run_connection_pool_load_test(concurrent_connections, duration)
        
        return {
            "success": True,
            "data": result,
            "message": f"Load test completed with {result.get('successful_operations', 0)} successful operations",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Load test error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to run load test: {str(e)}")

@pool_router.get("/analysis", response_model=Dict[str, Any])
async def analyze_pool_performance():
    """
    Analyze current pool performance and identify issues
    Phase 6.2: Pool performance analysis endpoint
    """
    try:
        analysis = db_service.analyze_pool_performance()
        return {
            "success": True,
            "data": analysis,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Pool analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze pool performance: {str(e)}")

@pool_router.post("/optimize", response_model=Dict[str, Any])
async def find_optimal_pool_configuration():
    """
    Find optimal pool configuration through systematic testing
    Phase 6.2: Pool configuration optimization endpoint
    """
    try:
        logger.info("🔍 Starting pool configuration optimization...")
        
        optimization_result = db_service.find_optimal_pool_configuration()
        
        return {
            "success": True,
            "data": optimization_result,
            "message": "Pool optimization analysis completed",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Pool optimization error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to optimize pool configuration: {str(e)}")

@pool_router.post("/simulate", response_model=Dict[str, Any])
async def simulate_pool_configuration(
    pool_size: int = Query(..., ge=1, le=100, description="Pool size to simulate"),
    max_overflow: int = Query(..., ge=0, le=50, description="Max overflow to simulate")
):
    """
    Simulate performance with different pool configuration
    Phase 6.2: Pool configuration simulation endpoint
    """
    try:
        logger.info(f"🎭 Simulating pool configuration: size={pool_size}, overflow={max_overflow}")
        
        simulation_result = db_service.simulate_pool_configuration(pool_size, max_overflow)
        
        return {
            "success": True,
            "data": simulation_result,
            "message": f"Simulation completed for pool_size={pool_size}, max_overflow={max_overflow}",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Pool simulation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to simulate pool configuration: {str(e)}")

@pool_router.get("/dashboard", response_model=Dict[str, Any])
async def get_pool_dashboard():
    """
    Get comprehensive pool monitoring dashboard data
    Phase 6.2: Pool monitoring dashboard endpoint
    """
    try:
        dashboard_data = {
            "pool_status": db_service.get_connection_pool_status(),
            "pool_statistics": db_service.get_connection_pool_statistics(),
            "pool_health": db_service.get_connection_pool_health(),
            "potential_leaks": db_service.detect_connection_leaks(),
            "optimization_recommendations": db_service.get_pool_optimization_recommendations()
        }
        
        return {
            "success": True,
            "data": dashboard_data,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Pool dashboard error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get pool dashboard: {str(e)}")

@pool_router.post("/reset-stats", response_model=Dict[str, Any])
async def reset_pool_statistics():
    """
    Reset connection pool statistics
    Phase 6.2: Pool statistics management endpoint
    """
    try:
        db_service.reset_pool_statistics()
        return {
            "success": True,
            "message": "Connection pool statistics reset successfully",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Reset pool stats error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to reset pool statistics: {str(e)}")

@pool_router.get("/export", response_model=Dict[str, Any])
async def export_pool_metrics():
    """
    Export connection pool metrics to file
    Phase 6.2: Pool metrics export endpoint
    """
    try:
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filepath = f"pool_metrics_{timestamp}.json"
        
        db_service.export_pool_metrics(filepath)
        
        return {
            "success": True,
            "message": f"Pool metrics exported to {filepath}",
            "filepath": filepath,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Export pool metrics error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to export pool metrics: {str(e)}")

@pool_router.get("/alerts", response_model=Dict[str, Any])
async def get_pool_alerts():
    """
    Get connection pool alerts and warnings
    Phase 6.2: Pool alerting endpoint
    """
    try:
        pool_health = db_service.get_connection_pool_health()
        pool_status = db_service.get_connection_pool_status()
        leaks = db_service.detect_connection_leaks()
        
        alerts = []
        
        # High utilization alert
        if pool_status.get('utilization_percentage', 0) > 85:
            alerts.append({
                'type': 'warning' if pool_status['utilization_percentage'] < 95 else 'critical',
                'category': 'utilization',
                'message': f"High pool utilization: {pool_status['utilization_percentage']:.1f}%",
                'recommendation': 'Consider increasing pool_size'
            })
        
        # Pool exhaustion alert
        if pool_status.get('pool_exhausted', False):
            alerts.append({
                'type': 'critical',
                'category': 'exhaustion',
                'message': 'Connection pool is exhausted',
                'recommendation': 'Increase max_overflow or pool_size immediately'
            })
        
        # Connection leak alert
        if leaks:
            alerts.append({
                'type': 'critical',
                'category': 'leaks',
                'message': f"{len(leaks)} potential connection leaks detected",
                'recommendation': 'Review application code for proper connection handling'
            })
        
        # Health score alert
        health_score = pool_health.get('health_score', 100)
        if health_score < 60:
            alerts.append({
                'type': 'warning' if health_score > 40 else 'critical',
                'category': 'health',
                'message': f"Pool health score is low: {health_score:.1f}/100",
                'recommendation': 'Review pool configuration and performance'
            })
        
        return {
            "success": True,
            "data": {
                "alerts": alerts,
                "alert_count": len(alerts),
                "has_critical_alerts": any(alert['type'] == 'critical' for alert in alerts),
                "has_warnings": any(alert['type'] == 'warning' for alert in alerts)
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Pool alerts error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get pool alerts: {str(e)}")

# Health check endpoint for pool monitoring
@pool_router.get("/ping", response_model=Dict[str, Any])
async def ping_pool_monitoring():
    """
    Simple ping endpoint for pool monitoring system health
    """
    return {
        "success": True,
        "message": "Connection pool monitoring is active",
        "timestamp": datetime.utcnow().isoformat()
    }