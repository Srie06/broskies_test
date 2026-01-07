"""
Production Database API Routes
Task 10.1: Production deployment API endpoints
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any, Optional, List
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

production_router = APIRouter(prefix="/production", tags=["Production Management"])

@production_router.get("/health")
async def production_health_check():
    """Comprehensive production health check"""
    try:
        from database.production.production_config import get_production_db_manager
        from database.production.health_checks import get_health_checker
        
        # Get production database manager
        db_manager = get_production_db_manager()
        
        if not db_manager._initialized:
            return {
                "status": "not_initialized",
                "healthy": False,
                "message": "Production database not initialized",
                "timestamp": datetime.utcnow().isoformat()
            }
        
        # Run comprehensive health checks
        health_checker = get_health_checker(db_manager)
        health_result = health_checker.run_all_health_checks()
        
        return health_result
        
    except Exception as e:
        logger.error(f"Production health check failed: {str(e)}")
        return {
            "status": "error",
            "healthy": False,
            "message": f"Health check failed: {str(e)}",
            "timestamp": datetime.utcnow().isoformat()
        }

@production_router.get("/health/history")
async def get_health_history(hours: int = 24):
    """Get health check history"""
    try:
        from database.production.production_config import get_production_db_manager
        from database.production.health_checks import get_health_checker
        
        db_manager = get_production_db_manager()
        health_checker = get_health_checker(db_manager)
        
        history = health_checker.get_health_history(hours)
        
        return {
            "status": "success",
            "period_hours": hours,
            "total_checks": len(history),
            "history": history
        }
        
    except Exception as e:
        logger.error(f"Error getting health history: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting health history: {str(e)}")

@production_router.get("/health/trends")
async def get_health_trends():
    """Get health trends and statistics"""
    try:
        from database.production.production_config import get_production_db_manager
        from database.production.health_checks import get_health_checker
        
        db_manager = get_production_db_manager()
        health_checker = get_health_checker(db_manager)
        
        trends = health_checker.get_health_trends()
        
        return {
            "status": "success",
            "trends": trends
        }
        
    except Exception as e:
        logger.error(f"Error getting health trends: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting health trends: {str(e)}")

@production_router.get("/config")
async def get_production_configuration():
    """Get production configuration summary"""
    try:
        from database.production.production_config import get_production_db_manager
        
        db_manager = get_production_db_manager()
        config_summary = db_manager.get_configuration_summary()
        
        return {
            "status": "success",
            "configuration": config_summary,
            "initialized": db_manager._initialized
        }
        
    except Exception as e:
        logger.error(f"Error getting production configuration: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting production configuration: {str(e)}")

@production_router.post("/initialize")
async def initialize_production_database():
    """Initialize production database (admin only)"""
    try:
        from database.production.production_config import initialize_production_database
        
        db_manager = initialize_production_database()
        
        return {
            "status": "success",
            "message": "Production database initialized successfully",
            "configuration": db_manager.get_configuration_summary(),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error initializing production database: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error initializing production database: {str(e)}")

@production_router.get("/runbooks")
async def list_operational_runbooks():
    """List all available operational runbooks"""
    try:
        from database.production.operational_runbooks import get_operational_runbooks
        
        runbooks = get_operational_runbooks()
        runbook_list = runbooks.list_all_runbooks()
        
        return {
            "status": "success",
            "total_runbooks": len(runbook_list),
            "runbooks": runbook_list
        }
        
    except Exception as e:
        logger.error(f"Error listing runbooks: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error listing runbooks: {str(e)}")

@production_router.get("/runbooks/{runbook_id}")
async def get_operational_runbook(runbook_id: str):
    """Get a specific operational runbook"""
    try:
        from database.production.operational_runbooks import get_operational_runbooks
        
        runbooks = get_operational_runbooks()
        runbook = runbooks.get_runbook(runbook_id)
        
        if not runbook:
            raise HTTPException(status_code=404, detail=f"Runbook {runbook_id} not found")
        
        return {
            "status": "success",
            "runbook": {
                "id": runbook.id,
                "title": runbook.title,
                "category": runbook.category.value,
                "severity": runbook.severity.value if runbook.severity else None,
                "description": runbook.description,
                "prerequisites": runbook.prerequisites,
                "steps": [
                    {
                        "step_number": step.step_number,
                        "title": step.title,
                        "description": step.description,
                        "command": step.command,
                        "expected_output": step.expected_output,
                        "troubleshooting": step.troubleshooting,
                        "estimated_time_minutes": step.estimated_time_minutes
                    }
                    for step in runbook.steps
                ],
                "rollback_steps": [
                    {
                        "step_number": step.step_number,
                        "title": step.title,
                        "description": step.description,
                        "command": step.command
                    }
                    for step in runbook.rollback_steps
                ],
                "contacts": runbook.contacts,
                "last_updated": runbook.last_updated
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting runbook: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting runbook: {str(e)}")

@production_router.get("/runbooks/category/{category}")
async def get_runbooks_by_category(category: str):
    """Get runbooks by category"""
    try:
        from database.production.operational_runbooks import get_operational_runbooks, RunbookCategory
        
        # Validate category
        try:
            category_enum = RunbookCategory(category)
        except ValueError:
            valid_categories = [cat.value for cat in RunbookCategory]
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid category. Valid categories: {', '.join(valid_categories)}"
            )
        
        runbooks = get_operational_runbooks()
        category_runbooks = runbooks.get_runbooks_by_category(category_enum)
        
        return {
            "status": "success",
            "category": category,
            "total_runbooks": len(category_runbooks),
            "runbooks": [
                {
                    "id": runbook.id,
                    "title": runbook.title,
                    "severity": runbook.severity.value if runbook.severity else None,
                    "description": runbook.description,
                    "steps_count": len(runbook.steps)
                }
                for runbook in category_runbooks
            ]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting runbooks by category: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting runbooks by category: {str(e)}")

@production_router.get("/runbooks/export/{runbook_id}")
async def export_runbook(runbook_id: str, format: str = "json"):
    """Export a runbook in specified format"""
    try:
        from database.production.operational_runbooks import get_operational_runbooks
        
        if format not in ["json", "markdown"]:
            raise HTTPException(status_code=400, detail="Format must be 'json' or 'markdown'")
        
        runbooks = get_operational_runbooks()
        exported_content = runbooks.export_runbook(runbook_id, format)
        
        return {
            "status": "success",
            "runbook_id": runbook_id,
            "format": format,
            "content": exported_content
        }
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error exporting runbook: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error exporting runbook: {str(e)}")

@production_router.get("/procedures/contacts")
async def get_emergency_contacts():
    """Get emergency contact information"""
    try:
        from database.production.operational_runbooks import get_operational_procedures
        
        procedures = get_operational_procedures()
        contacts = procedures.get_emergency_contacts()
        
        return {
            "status": "success",
            "emergency_contacts": contacts
        }
        
    except Exception as e:
        logger.error(f"Error getting emergency contacts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting emergency contacts: {str(e)}")

@production_router.get("/procedures/maintenance-windows")
async def get_maintenance_windows():
    """Get maintenance window information"""
    try:
        from database.production.operational_runbooks import get_operational_procedures
        
        procedures = get_operational_procedures()
        windows = procedures.get_maintenance_windows()
        
        return {
            "status": "success",
            "maintenance_windows": windows
        }
        
    except Exception as e:
        logger.error(f"Error getting maintenance windows: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting maintenance windows: {str(e)}")

@production_router.get("/procedures/sla-targets")
async def get_sla_targets():
    """Get SLA targets and objectives"""
    try:
        from database.production.operational_runbooks import get_operational_procedures
        
        procedures = get_operational_procedures()
        sla_targets = procedures.get_sla_targets()
        
        return {
            "status": "success",
            "sla_targets": sla_targets
        }
        
    except Exception as e:
        logger.error(f"Error getting SLA targets: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting SLA targets: {str(e)}")

@production_router.get("/status/summary")
async def get_production_status_summary():
    """Get comprehensive production status summary"""
    try:
        from database.production.production_config import get_production_db_manager
        from database.production.health_checks import get_health_checker
        
        db_manager = get_production_db_manager()
        
        # Get basic status
        status_summary = {
            "timestamp": datetime.utcnow().isoformat(),
            "database_initialized": db_manager._initialized,
            "configuration": db_manager.get_configuration_summary() if db_manager._initialized else None
        }
        
        if db_manager._initialized:
            # Get health status
            health_checker = get_health_checker(db_manager)
            health_result = health_checker.run_all_health_checks()
            
            status_summary.update({
                "overall_health": health_result["overall_status"],
                "healthy": health_result["healthy"],
                "health_summary": health_result["summary"],
                "last_health_check": health_result["timestamp"]
            })
            
            # Get health trends
            trends = health_checker.get_health_trends()
            if "error" not in trends:
                status_summary["health_trends"] = {
                    "healthy_percent_24h": trends["health_distribution"]["healthy_percent"],
                    "avg_response_time_ms": trends["performance"]["avg_response_time_ms"]
                }
        
        return {
            "status": "success",
            "production_status": status_summary
        }
        
    except Exception as e:
        logger.error(f"Error getting production status summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting production status summary: {str(e)}")

@production_router.post("/validate-config")
async def validate_production_config():
    """Validate production configuration"""
    try:
        from database.production.production_config import ProductionDatabaseConfig
        
        config = ProductionDatabaseConfig.from_environment()
        validation_result = config.validate_configuration()
        
        return {
            "status": "success",
            "validation": validation_result
        }
        
    except Exception as e:
        logger.error(f"Error validating production config: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error validating production config: {str(e)}")

@production_router.get("/deployment/checklist")
async def get_deployment_checklist():
    """Get production deployment checklist"""
    checklist = {
        "pre_deployment": [
            {
                "item": "Environment variables configured",
                "description": "All required environment variables are set",
                "critical": True
            },
            {
                "item": "Database backup completed",
                "description": "Full database backup created and verified",
                "critical": True
            },
            {
                "item": "Staging tests passed",
                "description": "All tests pass in staging environment",
                "critical": True
            },
            {
                "item": "Maintenance window scheduled",
                "description": "Deployment window communicated to stakeholders",
                "critical": False
            },
            {
                "item": "Rollback plan prepared",
                "description": "Rollback procedures documented and tested",
                "critical": True
            }
        ],
        "deployment": [
            {
                "item": "Production configuration validated",
                "description": "Configuration passes all validation checks",
                "endpoint": "/api/v3/database/production/validate-config"
            },
            {
                "item": "Database initialized",
                "description": "Production database connection established",
                "endpoint": "/api/v3/database/production/initialize"
            },
            {
                "item": "Health checks passing",
                "description": "All health checks return healthy status",
                "endpoint": "/api/v3/database/production/health"
            },
            {
                "item": "Monitoring enabled",
                "description": "Performance and health monitoring active",
                "endpoint": "/api/v3/database/production/status/summary"
            }
        ],
        "post_deployment": [
            {
                "item": "Smoke tests completed",
                "description": "Basic functionality verified in production",
                "critical": True
            },
            {
                "item": "Performance baseline established",
                "description": "Initial performance metrics recorded",
                "critical": False
            },
            {
                "item": "Alerting configured",
                "description": "Alert rules configured and tested",
                "critical": True
            },
            {
                "item": "Documentation updated",
                "description": "Operational documentation reflects current state",
                "critical": False
            }
        ]
    }
    
    return {
        "status": "success",
        "deployment_checklist": checklist
    }

# Health check endpoint for load balancers
@production_router.get("/ping")
async def production_ping():
    """Simple ping endpoint for load balancer health checks"""
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "broskieshub-database-production"
    }