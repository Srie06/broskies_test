"""
V2 Repository Scanning Router - Enterprise Grade with Celery Integration
Refactored to use distributed task processing with RabbitMQ and Redis
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import redis
import logging
from datetime import datetime
from config import settings
import os

# Import Celery tasks
from celery_worker import analyze_repository_task, batch_analyze_repositories

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v2/scan", tags=["scanning-v2"])

# Redis client for state management
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
redis_client = redis.from_url(REDIS_URL, decode_responses=True)

class AnalyzeRequest(BaseModel):
    """Request model for repository analysis"""
    repo: str  # owner/repo or full GitHub URL
    github_token: Optional[str] = None

class BatchAnalyzeRequest(BaseModel):
    """Request model for batch repository analysis"""
    repos: List[str]  # List of owner/repo or full GitHub URLs
    github_token: Optional[str] = None

class ScanStatusResponse(BaseModel):
    """Response model for scan status"""
    scan_id: str
    status: str  # "initializing", "fetching_data", "analyzing_code", "computing_scores", "completed", "error"
    progress: int  # 0-100
    message: Optional[str] = None
    updated_at: str

class ScanResultResponse(BaseModel):
    """Response model for scan results"""
    scan_id: str
    repository: str
    overall_score: float
    quality_score: float
    activity_score: float
    authenticity_score: float
    validation_confidence: float
    processing_time_ms: int
    risk_flags: List[str]
    human_readable_explanation: str
    timestamp: str

@router.post("/analyze")
async def analyze_repository(request: AnalyzeRequest):
    """
    V2 Enterprise Repository Analysis Endpoint
    
    Triggers a Celery task for distributed processing with:
    - AST-based cyclomatic complexity analysis
    - Statistical bot detection with commit timing regularity
    - Stargazer clustering detection for fake engagement
    - Human variation override for AI detection
    - Persistent state management in Redis
    - Result storage in PostgreSQL
    
    Returns immediately with scan_id for status polling
    """
    try:
        # Generate scan ID
        scan_id = f"scan_{request.repo.replace('/', '_')}_{int(datetime.utcnow().timestamp())}"
        
        # Initialize scan state in Redis
        scan_key = f"scan:{scan_id}"
        redis_client.hset(scan_key, mapping={
            "scan_id": scan_id,
            "repository": request.repo,
            "status": "queued",
            "progress": 0,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        })
        redis_client.expire(scan_key, 86400)  # 24 hour expiration
        
        # Trigger Celery task (distributed processing)
        task = analyze_repository_task.delay(
            request.repo,
            scan_id,
            request.github_token or settings.GITHUB_PUBLIC_TOKEN
        )
        
        # Store task ID for tracking
        redis_client.hset(scan_key, "task_id", task.id)
        
        logger.info(f"Queued repository analysis: {request.repo} (scan_id: {scan_id}, task_id: {task.id})")
        
        return {
            "scan_id": scan_id,
            "task_id": task.id,
            "status": "queued",
            "message": f"Repository analysis queued for {request.repo}. Use /status/{scan_id} to track progress.",
            "status_endpoint": f"/api/v2/scan/status/{scan_id}",
            "results_endpoint": f"/api/v2/scan/results/{scan_id}"
        }
        
    except Exception as e:
        logger.error(f"Failed to queue analysis for {request.repo}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to queue analysis: {str(e)}")

@router.post("/batch-analyze")
async def batch_analyze(request: BatchAnalyzeRequest):
    """
    Batch Repository Analysis Endpoint
    
    Triggers multiple Celery tasks for parallel distributed processing
    Returns list of scan_ids for tracking each repository
    """
    try:
        # Trigger batch analysis task
        task = batch_analyze_repositories.delay(
            request.repos,
            request.github_token or settings.GITHUB_PUBLIC_TOKEN
        )
        
        logger.info(f"Queued batch analysis for {len(request.repos)} repositories (task_id: {task.id})")
        
        return {
            "batch_task_id": task.id,
            "repository_count": len(request.repos),
            "status": "queued",
            "message": f"Batch analysis queued for {len(request.repos)} repositories",
            "batch_status_endpoint": f"/api/v2/scan/batch-status/{task.id}"
        }
        
    except Exception as e:
        logger.error(f"Failed to queue batch analysis: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to queue batch analysis: {str(e)}")

@router.get("/status/{scan_id}")
async def get_scan_status(scan_id: str):
    """
    Get Real-time Scan Status from Redis
    
    Returns current progress and status of the analysis
    Frontend can poll this endpoint for progress updates
    """
    try:
        scan_key = f"scan:{scan_id}"
        scan_data = redis_client.hgetall(scan_key)
        
        if not scan_data:
            raise HTTPException(status_code=404, detail=f"Scan {scan_id} not found")
        
        return ScanStatusResponse(
            scan_id=scan_data.get("scan_id", scan_id),
            status=scan_data.get("status", "unknown"),
            progress=int(scan_data.get("progress", 0)),
            message=scan_data.get("message"),
            updated_at=scan_data.get("updated_at", datetime.utcnow().isoformat())
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get scan status for {scan_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get scan status: {str(e)}")

@router.get("/results/{scan_id}")
async def get_scan_results(scan_id: str):
    """
    Get Completed Scan Results from Redis
    
    Returns comprehensive validation results including:
    - Overall, quality, activity, and authenticity scores
    - Detailed metrics breakdown
    - Risk flags and human-readable explanation
    - Processing time and confidence metrics
    """
    try:
        # Check scan status first
        scan_key = f"scan:{scan_id}"
        scan_data = redis_client.hgetall(scan_key)
        
        if not scan_data:
            raise HTTPException(status_code=404, detail=f"Scan {scan_id} not found")
        
        status = scan_data.get("status")
        
        if status != "completed":
            if status == "error":
                error_message = scan_data.get("error", "Unknown error occurred")
                raise HTTPException(status_code=500, detail=f"Scan failed: {error_message}")
            else:
                raise HTTPException(
                    status_code=202,
                    detail=f"Scan still in progress. Current status: {status}, progress: {scan_data.get('progress', 0)}%"
                )
        
        # Get results from Redis
        result_key = f"result:{scan_id}"
        result_data = redis_client.get(result_key)
        
        if not result_data:
            raise HTTPException(status_code=404, detail=f"Results for scan {scan_id} not found")
        
        import json
        result = json.loads(result_data)
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get scan results for {scan_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get scan results: {str(e)}")

@router.get("/batch-status/{task_id}")
async def get_batch_status(task_id: str):
    """
    Get Batch Analysis Status
    
    Returns status of all repositories in the batch
    """
    try:
        from celery.result import AsyncResult
        from celery_worker import app as celery_app
        
        task_result = AsyncResult(task_id, app=celery_app)
        
        if task_result.ready():
            if task_result.successful():
                results = task_result.result
                return {
                    "batch_task_id": task_id,
                    "status": "completed",
                    "repositories": results
                }
            else:
                return {
                    "batch_task_id": task_id,
                    "status": "failed",
                    "error": str(task_result.result)
                }
        else:
            return {
                "batch_task_id": task_id,
                "status": "processing",
                "message": "Batch analysis in progress"
            }
            
    except Exception as e:
        logger.error(f"Failed to get batch status for {task_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get batch status: {str(e)}")

@router.delete("/cleanup/{scan_id}")
async def cleanup_scan(scan_id: str):
    """
    Clean up Scan Data from Redis
    
    Removes scan progress and results from Redis
    """
    try:
        scan_key = f"scan:{scan_id}"
        result_key = f"result:{scan_id}"
        
        deleted_scan = redis_client.delete(scan_key)
        deleted_result = redis_client.delete(result_key)
        
        return {
            "scan_id": scan_id,
            "cleaned_up": deleted_scan + deleted_result > 0,
            "message": "Scan data cleaned up successfully"
        }
        
    except Exception as e:
        logger.error(f"Failed to cleanup scan {scan_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to cleanup scan: {str(e)}")

@router.get("/health")
async def health_check():
    """
    Health Check Endpoint
    
    Verifies connectivity to Redis and Celery
    """
    try:
        # Check Redis connectivity
        redis_client.ping()
        redis_status = "healthy"
    except Exception as e:
        redis_status = f"unhealthy: {str(e)}"
    
    try:
        # Check Celery connectivity
        from celery_worker import app as celery_app
        inspect = celery_app.control.inspect()
        active_workers = inspect.active()
        celery_status = "healthy" if active_workers else "no workers available"
    except Exception as e:
        celery_status = f"unhealthy: {str(e)}"
    
    overall_status = "healthy" if redis_status == "healthy" and "healthy" in celery_status else "degraded"
    
    return {
        "status": overall_status,
        "redis": redis_status,
        "celery": celery_status,
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/stats")
async def get_system_stats():
    """
    System Statistics Endpoint
    
    Returns statistics about scans and system performance
    """
    try:
        # Get all scan keys
        scan_keys = redis_client.keys("scan:*")
        
        # Count by status
        status_counts = {
            "queued": 0,
            "processing": 0,
            "completed": 0,
            "error": 0
        }
        
        for key in scan_keys:
            scan_data = redis_client.hgetall(key)
            status = scan_data.get("status", "unknown")
            if status in status_counts:
                status_counts[status] += 1
        
        # Get Celery worker stats
        from celery_worker import app as celery_app
        inspect = celery_app.control.inspect()
        
        active_tasks = inspect.active()
        registered_tasks = inspect.registered()
        
        worker_count = len(active_tasks) if active_tasks else 0
        active_task_count = sum(len(tasks) for tasks in active_tasks.values()) if active_tasks else 0
        
        return {
            "total_scans": len(scan_keys),
            "scans_by_status": status_counts,
            "celery_workers": worker_count,
            "active_tasks": active_task_count,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get system stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get system stats: {str(e)}")
