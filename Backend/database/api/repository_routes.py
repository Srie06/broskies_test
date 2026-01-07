"""
Repository Analysis API Routes
Handles CRUD operations for individual repository analysis data
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional
import logging
from datetime import datetime

# Import database service
try:
    from database.services.database_service import get_db_service
    from database.models.repository_analysis import RepositoryAnalysis
    DATABASE_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Database services not available: {e}")
    DATABASE_AVAILABLE = False

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/repositories", tags=["repository-analysis"])

@router.get("/user/{username}")
async def get_user_repositories(
    username: str,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sort_by: str = Query("overall_score", regex="^(overall_score|analyzed_at|repository_name|stars)$"),
    sort_order: str = Query("desc", regex="^(asc|desc)$"),
    language_filter: Optional[str] = Query(None),
    min_score: Optional[float] = Query(None, ge=0, le=100)
):
    """
    Get all repository analyses for a specific user
    
    Parameters:
    - username: GitHub username
    - limit: Number of repositories to return (1-100)
    - offset: Number of repositories to skip
    - sort_by: Field to sort by (overall_score, analyzed_at, repository_name, stars)
    - sort_order: Sort order (asc, desc)
    - language_filter: Filter by programming language
    - min_score: Minimum overall score filter
    """
    if not DATABASE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database services not available")
    
    try:
        logger.info(f"🔍 Fetching repositories for user: {username}")
        
        db_service = get_db_service()
        
        # Build query filters
        filters = {'github_username': username}
        if language_filter:
            filters['primary_language'] = language_filter
        if min_score is not None:
            filters['min_overall_score'] = min_score
        
        # Get repositories with pagination and sorting
        repositories = db_service.get_user_repositories(
            username=username,
            limit=limit,
            offset=offset,
            sort_by=sort_by,
            sort_order=sort_order,
            filters=filters
        )
        
        # Get total count for pagination
        total_count = db_service.get_user_repositories_count(username, filters)
        
        logger.info(f"✅ Found {len(repositories)} repositories for {username} (total: {total_count})")
        
        return {
            "username": username,
            "repositories": [repo.to_dict() for repo in repositories],
            "pagination": {
                "total": total_count,
                "limit": limit,
                "offset": offset,
                "has_more": offset + len(repositories) < total_count
            },
            "filters": {
                "sort_by": sort_by,
                "sort_order": sort_order,
                "language_filter": language_filter,
                "min_score": min_score
            }
        }
        
    except Exception as e:
        logger.error(f"❌ Error fetching repositories for {username}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch repositories: {str(e)}")

@router.get("/user/{username}/repository/{repository_slug}")
async def get_repository_details(
    username: str,
    repository_slug: str,
    include_detailed_data: bool = Query(False)
):
    """
    Get detailed analysis for a specific repository
    
    Parameters:
    - username: GitHub username (repository owner)
    - repository_slug: Repository name (e.g., "Movie-Finder")
    - include_detailed_data: Include file analysis details and V3 data
    """
    if not DATABASE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database services not available")
    
    try:
        logger.info(f"🔍 Fetching repository details: {username}/{repository_slug}")
        
        db_service = get_db_service()
        
        # Get repository analysis
        repository = db_service.get_repository_analysis(username, repository_slug)
        
        if not repository:
            raise HTTPException(
                status_code=404, 
                detail=f"Repository analysis not found: {username}/{repository_slug}"
            )
        
        logger.info(f"✅ Repository details found for {username}/{repository_slug}")
        
        return {
            "repository": repository.to_dict(include_detailed_data=include_detailed_data),
            "analysis_summary": {
                "total_files": repository.files_analyzed,
                "complexity_rating": _get_complexity_rating(repository.complexity_score),
                "quality_rating": _get_score_rating(repository.quality_score),
                "authenticity_status": repository.authenticity_pattern,
                "last_analyzed": repository.analyzed_at.isoformat() if repository.analyzed_at else None
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error fetching repository details for {username}/{repository_slug}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch repository details: {str(e)}")

@router.get("/user/{username}/stats")
async def get_user_repository_stats(username: str):
    """
    Get repository analysis statistics for a user
    
    Returns aggregated statistics across all analyzed repositories
    """
    if not DATABASE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database services not available")
    
    try:
        logger.info(f"📊 Calculating repository stats for user: {username}")
        
        db_service = get_db_service()
        
        # Get repository statistics
        stats = db_service.get_user_repository_stats(username)
        
        if not stats:
            return {
                "username": username,
                "total_repositories": 0,
                "message": "No repository analyses found for this user"
            }
        
        logger.info(f"✅ Repository stats calculated for {username}")
        
        return {
            "username": username,
            "total_repositories": stats.get('total_repositories', 0),
            "average_scores": {
                "overall": round(stats.get('avg_overall_score', 0), 1),
                "quality": round(stats.get('avg_quality_score', 0), 1),
                "activity": round(stats.get('avg_activity_score', 0), 1),
                "authenticity": round(stats.get('avg_authenticity_score', 0), 1)
            },
            "top_repository": {
                "name": stats.get('top_repo_name'),
                "score": stats.get('top_repo_score')
            },
            "languages": stats.get('languages', []),
            "total_files_analyzed": stats.get('total_files_analyzed', 0),
            "last_analysis": stats.get('last_analysis_date')
        }
        
    except Exception as e:
        logger.error(f"❌ Error calculating repository stats for {username}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to calculate repository stats: {str(e)}")

@router.delete("/user/{username}/repository/{repository_slug}")
async def delete_repository_analysis(username: str, repository_slug: str):
    """
    Delete a specific repository analysis
    
    Parameters:
    - username: GitHub username (repository owner)
    - repository_slug: Repository name to delete
    """
    if not DATABASE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database services not available")
    
    try:
        logger.info(f"🗑️ Deleting repository analysis: {username}/{repository_slug}")
        
        db_service = get_db_service()
        
        # Delete repository analysis
        success = db_service.delete_repository_analysis(username, repository_slug)
        
        if not success:
            raise HTTPException(
                status_code=404,
                detail=f"Repository analysis not found: {username}/{repository_slug}"
            )
        
        logger.info(f"✅ Repository analysis deleted: {username}/{repository_slug}")
        
        return {
            "message": f"Repository analysis deleted successfully: {username}/{repository_slug}",
            "deleted_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error deleting repository analysis for {username}/{repository_slug}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete repository analysis: {str(e)}")

# Helper functions
def _get_complexity_rating(score: float) -> str:
    """Convert complexity score to human-readable rating"""
    if score >= 80:
        return "Very High"
    elif score >= 60:
        return "High"
    elif score >= 40:
        return "Medium"
    elif score >= 20:
        return "Low"
    else:
        return "Very Low"

def _get_score_rating(score: float) -> str:
    """Convert score to human-readable rating"""
    if score >= 90:
        return "Excellent"
    elif score >= 80:
        return "Very Good"
    elif score >= 70:
        return "Good"
    elif score >= 60:
        return "Fair"
    elif score >= 50:
        return "Average"
    else:
        return "Below Average"