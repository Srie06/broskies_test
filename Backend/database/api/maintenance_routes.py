"""
Database Maintenance API Routes for BroskiesHub V3
FastAPI endpoints for database maintenance operations and monitoring
Phase 6.3: Maintenance API endpoints
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any, Optional
import logging

from database.services.database_service import get_db_service
from database.maintenance.database_maintenance import get_maintenance_manager
from database.maintenance.maintenance_scheduler import get_maintenance_scheduler

logger = logging.getLogger(__name__)

maintenance_router = APIRouter(prefix="/maintenance", tags=["Database Maintenance"])

@maintenance_router.get("/status")
async def get_maintenance_status():
    """Get current maintenance system status"""
    try:
        db = get_db_service()
        maintenance_manager = get_maintenance_manager(db)
        scheduler = get_maintenance_scheduler(db)
        
        # Get table bloat status
        bloat_status = maintenance_manager.check_table_bloat()
        
        # Get scheduler status
        scheduler_status = scheduler.get_scheduler_status()
        
        # Get maintenance recommendations
        recommendations = maintenance_manager.get_maintenance_schedule_recommendations()
        
        return {
            "status": "success",
            "maintenance_system": {
                "scheduler_running": scheduler_status['is_running'],
                "is_low_traffic_period": scheduler_status['is_low_traffic_period'],
                "last_maintenance_operations": scheduler_status['last_maintenance']
            },
            "database_health": {
                "table_bloat": bloat_status,
                "maintenance_urgency": recommendations.get('maintenance_urgency', 'unknown'),
                "recommended_schedule": recommendations.get('recommended_schedule', {})
            },
            "next_scheduled_jobs": scheduler_status['next_scheduled_jobs']
        }
        
    except Exception as e:
        logger.error(f"Error getting maintenance status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting maintenance status: {str(e)}")

@maintenance_router.post("/vacuum")
async def run_vacuum_analyze(
    background_tasks: BackgroundTasks,
    table_name: str = "user_profiles",
    full_vacuum: bool = False
):
    """Run VACUUM ANALYZE on specified table"""
    try:
        db = get_db_service()
        maintenance_manager = get_maintenance_manager(db)
        
        # Run in background to avoid timeout
        def run_vacuum():
            return maintenance_manager.run_vacuum_analyze(table_name, full_vacuum)
        
        background_tasks.add_task(run_vacuum)
        
        return {
            "status": "started",
            "message": f"{'VACUUM FULL ANALYZE' if full_vacuum else 'VACUUM ANALYZE'} started for table: {table_name}",
            "operation": "vacuum_analyze",
            "table": table_name,
            "full_vacuum": full_vacuum
        }
        
    except Exception as e:
        logger.error(f"Error starting vacuum operation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error starting vacuum operation: {str(e)}")

@maintenance_router.post("/reindex")
async def run_reindex(
    background_tasks: BackgroundTasks,
    table_name: str = "user_profiles",
    index_name: Optional[str] = None
):
    """Run REINDEX on specified index or table"""
    try:
        db = get_db_service()
        maintenance_manager = get_maintenance_manager(db)
        
        # Run in background to avoid timeout
        def run_reindex_task():
            return maintenance_manager.run_reindex(index_name, table_name)
        
        background_tasks.add_task(run_reindex_task)
        
        return {
            "status": "started",
            "message": f"REINDEX started for {'index: ' + index_name if index_name else 'table: ' + table_name}",
            "operation": "reindex",
            "table": table_name,
            "index_name": index_name
        }
        
    except Exception as e:
        logger.error(f"Error starting reindex operation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error starting reindex operation: {str(e)}")

@maintenance_router.post("/analyze")
async def update_statistics(table_name: str = "user_profiles"):
    """Update table statistics using ANALYZE"""
    try:
        db = get_db_service()
        maintenance_manager = get_maintenance_manager(db)
        
        result = maintenance_manager.update_table_statistics(table_name)
        
        return {
            "status": "success" if result.get('success') else "failed",
            "result": result
        }
        
    except Exception as e:
        logger.error(f"Error updating statistics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error updating statistics: {str(e)}")

@maintenance_router.get("/bloat-check")
async def check_table_bloat(table_name: str = "user_profiles"):
    """Check table bloat and get maintenance recommendations"""
    try:
        db = get_db_service()
        maintenance_manager = get_maintenance_manager(db)
        
        bloat_info = maintenance_manager.check_table_bloat(table_name)
        
        return {
            "status": "success",
            "bloat_analysis": bloat_info
        }
        
    except Exception as e:
        logger.error(f"Error checking table bloat: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error checking table bloat: {str(e)}")

@maintenance_router.post("/cleanup-audit-logs")
async def cleanup_audit_logs(retention_days: int = 90):
    """Clean up old audit logs"""
    try:
        db = get_db_service()
        maintenance_manager = get_maintenance_manager(db)
        
        result = maintenance_manager.cleanup_old_audit_logs(retention_days)
        
        return {
            "status": "success" if result.get('success') else "failed",
            "result": result
        }
        
    except Exception as e:
        logger.error(f"Error cleaning up audit logs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error cleaning up audit logs: {str(e)}")

@maintenance_router.post("/full-maintenance")
async def run_full_maintenance(
    background_tasks: BackgroundTasks,
    include_reindex: bool = False
):
    """Run complete maintenance routine"""
    try:
        db = get_db_service()
        maintenance_manager = get_maintenance_manager(db)
        
        # Run in background due to potentially long execution time
        def run_full_maintenance_task():
            return maintenance_manager.run_full_maintenance(include_reindex)
        
        background_tasks.add_task(run_full_maintenance_task)
        
        return {
            "status": "started",
            "message": "Full maintenance routine started",
            "operation": "full_maintenance",
            "include_reindex": include_reindex,
            "estimated_duration_minutes": "5-30 depending on database size"
        }
        
    except Exception as e:
        logger.error(f"Error starting full maintenance: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error starting full maintenance: {str(e)}")

@maintenance_router.get("/history")
async def get_maintenance_history(limit: int = 50):
    """Get maintenance operation history"""
    try:
        db = get_db_service()
        maintenance_manager = get_maintenance_manager(db)
        
        history = maintenance_manager.get_maintenance_history(limit)
        
        return {
            "status": "success",
            "maintenance_history": history,
            "total_operations": len(history)
        }
        
    except Exception as e:
        logger.error(f"Error getting maintenance history: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting maintenance history: {str(e)}")

@maintenance_router.get("/recommendations")
async def get_maintenance_recommendations():
    """Get maintenance schedule recommendations"""
    try:
        db = get_db_service()
        maintenance_manager = get_maintenance_manager(db)
        
        recommendations = maintenance_manager.get_maintenance_schedule_recommendations()
        
        return {
            "status": "success",
            "recommendations": recommendations
        }
        
    except Exception as e:
        logger.error(f"Error getting maintenance recommendations: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting maintenance recommendations: {str(e)}")

# Scheduler management endpoints

@maintenance_router.get("/scheduler/status")
async def get_scheduler_status():
    """Get maintenance scheduler status"""
    try:
        db = get_db_service()
        scheduler = get_maintenance_scheduler(db)
        
        status = scheduler.get_scheduler_status()
        
        return {
            "status": "success",
            "scheduler": status
        }
        
    except Exception as e:
        logger.error(f"Error getting scheduler status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting scheduler status: {str(e)}")

@maintenance_router.post("/scheduler/start")
async def start_scheduler():
    """Start the maintenance scheduler"""
    try:
        db = get_db_service()
        scheduler = get_maintenance_scheduler(db)
        
        scheduler.start_scheduler()
        
        return {
            "status": "success",
            "message": "Maintenance scheduler started"
        }
        
    except Exception as e:
        logger.error(f"Error starting scheduler: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error starting scheduler: {str(e)}")

@maintenance_router.post("/scheduler/stop")
async def stop_scheduler():
    """Stop the maintenance scheduler"""
    try:
        db = get_db_service()
        scheduler = get_maintenance_scheduler(db)
        
        scheduler.stop_scheduler()
        
        return {
            "status": "success",
            "message": "Maintenance scheduler stopped"
        }
        
    except Exception as e:
        logger.error(f"Error stopping scheduler: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error stopping scheduler: {str(e)}")

@maintenance_router.post("/scheduler/trigger/{operation}")
async def trigger_maintenance_operation(operation: str):
    """Manually trigger a specific maintenance operation"""
    try:
        db = get_db_service()
        scheduler = get_maintenance_scheduler(db)
        
        valid_operations = [
            'vacuum_analyze', 'update_statistics', 'reindex', 
            'cleanup_audit_logs', 'bloat_check', 'full_maintenance'
        ]
        
        if operation not in valid_operations:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid operation. Valid operations: {', '.join(valid_operations)}"
            )
        
        result = scheduler.trigger_maintenance_now(operation)
        
        return {
            "status": "success" if result.get('success') else "failed",
            "operation": operation,
            "result": result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error triggering maintenance operation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error triggering maintenance operation: {str(e)}")

@maintenance_router.put("/scheduler/config")
async def update_scheduler_config(config: Dict[str, Any]):
    """Update maintenance scheduler configuration"""
    try:
        db = get_db_service()
        scheduler = get_maintenance_scheduler(db)
        
        scheduler.update_config(config)
        
        return {
            "status": "success",
            "message": "Scheduler configuration updated",
            "new_config": scheduler.config
        }
        
    except Exception as e:
        logger.error(f"Error updating scheduler config: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error updating scheduler config: {str(e)}")

@maintenance_router.get("/export/report")
async def export_maintenance_report():
    """Export comprehensive maintenance report"""
    try:
        db = get_db_service()
        maintenance_manager = get_maintenance_manager(db)
        
        # Generate report filename with timestamp
        from datetime import datetime
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filepath = f"maintenance_report_{timestamp}.json"
        
        maintenance_manager.export_maintenance_report(filepath)
        
        return {
            "status": "success",
            "message": f"Maintenance report exported to {filepath}",
            "filepath": filepath
        }
        
    except Exception as e:
        logger.error(f"Error exporting maintenance report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error exporting maintenance report: {str(e)}")

# Health check endpoint for maintenance system
@maintenance_router.get("/health")
async def maintenance_system_health():
    """Check maintenance system health"""
    try:
        db = get_db_service()
        maintenance_manager = get_maintenance_manager(db)
        scheduler = get_maintenance_scheduler(db)
        
        # Check if maintenance system is working
        bloat_check = maintenance_manager.check_table_bloat()
        scheduler_status = scheduler.get_scheduler_status()
        
        health_status = {
            "maintenance_manager": "healthy" if bloat_check else "unhealthy",
            "scheduler": "running" if scheduler_status['is_running'] else "stopped",
            "last_successful_maintenance": None,
            "system_status": "healthy"
        }
        
        # Find last successful maintenance
        last_maintenance = scheduler_status.get('last_maintenance', {})
        for op_name, op_data in last_maintenance.items():
            if op_data.get('success'):
                if not health_status['last_successful_maintenance'] or op_data['timestamp'] > health_status['last_successful_maintenance']:
                    health_status['last_successful_maintenance'] = op_data['timestamp']
        
        # Determine overall system status
        if not scheduler_status['is_running']:
            health_status['system_status'] = "warning"
        
        if not bloat_check:
            health_status['system_status'] = "unhealthy"
        
        return {
            "status": "success",
            "health": health_status,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error checking maintenance system health: {str(e)}")
        return {
            "status": "error",
            "health": {
                "system_status": "unhealthy",
                "error": str(e)
            },
            "timestamp": datetime.utcnow().isoformat()
        }