"""
Database API Routes for BroskiesHub V3
FastAPI endpoints for database operations and profile management
PostgreSQL-only implementation with performance monitoring
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, Optional, List
import logging

from database.services.database_service import get_db_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v3/database", tags=["database"])

# Import and include performance monitoring routes
from database.api.performance_routes import performance_router
from database.api.pool_monitoring_routes import pool_router
from database.api.maintenance_routes import maintenance_router
from database.api.cache_routes import cache_router
# from database.production.production_routes import production_router  # Temporarily disabled

router.include_router(performance_router, prefix="", tags=["Performance Monitoring"])
router.include_router(pool_router, prefix="", tags=["Connection Pool Monitoring"])
router.include_router(maintenance_router, prefix="", tags=["Database Maintenance"])
router.include_router(cache_router, prefix="", tags=["Redis Cache Management"])
# router.include_router(production_router, prefix="", tags=["Production Management"])  # Temporarily disabled

@router.get("/health")
async def database_health():
    """Check PostgreSQL database health and connection status"""
    try:
        db = get_db_service()
        success, message = db.test_connection()
        
        if success:
            stats = db.get_database_stats()
            return {
                "status": "healthy",
                "database_type": "PostgreSQL",
                "connection": message,
                "statistics": stats
            }
        else:
            return {
                "status": "unhealthy",
                "database_type": "PostgreSQL",
                "error": message
            }
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Database health check failed: {str(e)}")

@router.post("/save-analysis")
async def save_analysis_results(analysis_data: Dict[str, Any]):
    """Save V3 analysis results to PostgreSQL database"""
    try:
        db = get_db_service()
        
        # Validate required fields
        if not analysis_data.get('username'):
            raise HTTPException(status_code=400, detail="Username is required")
        
        success = db.save_user_to_db(analysis_data)
        
        if success:
            return {
                "status": "success",
                "message": f"Analysis data saved for user: {analysis_data['username']}",
                "username": analysis_data['username']
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to save analysis data")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error saving analysis data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error saving analysis data: {str(e)}")

@router.get("/profile/{username}")
async def get_user_profile(username: str, include_sensitive: bool = False):
    """Get user profile by GitHub username"""
    try:
        logger.info(f"🔍 Fetching profile for user: {username}")
        db = get_db_service()
        profile = db.get_user_profile(username, include_sensitive=include_sensitive)
        
        if profile:
            logger.info(f"✅ Profile found for user: {username}")
            return {
                "status": "success",
                "profile": profile
            }
        else:
            logger.warning(f"❌ Profile not found for user: {username}")
            raise HTTPException(status_code=404, detail=f"User profile not found: {username}")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error fetching user profile: {str(e)}")
        import traceback
        logger.error(f"❌ Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Error fetching user profile: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching user profile: {str(e)}")

@router.put("/profile/{username}/complete")
async def complete_user_profile(username: str, profile_data: Dict[str, Any]):
    """Update user profile completion data"""
    try:
        db = get_db_service()
        success = db.update_profile_completion(username, profile_data)
        
        if success:
            return {
                "status": "success",
                "message": f"Profile updated for user: {username}",
                "username": username
            }
        else:
            raise HTTPException(status_code=404, detail=f"User not found: {username}")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating profile: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error updating profile: {str(e)}")

@router.get("/stats")
async def get_database_statistics():
    """Get comprehensive PostgreSQL database statistics"""
    try:
        db = get_db_service()
        stats = db.get_database_stats()
        
        return {
            "status": "success",
            "database_type": "PostgreSQL",
            "statistics": stats
        }
        
    except Exception as e:
        logger.error(f"Error fetching database stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching database stats: {str(e)}")

@router.get("/users")
async def list_users(limit: int = 50, offset: int = 0, scan_completed: Optional[bool] = None):
    """List users with pagination and filtering"""
    try:
        db = get_db_service()
        
        with db.SessionLocal() as session:
            from database.models.user_profile import UserProfile
            
            query = session.query(UserProfile)
            
            # Apply filters
            if scan_completed is not None:
                query = query.filter(UserProfile.scan_completed == scan_completed)
            
            # Apply pagination
            users = query.offset(offset).limit(limit).all()
            total_count = query.count()
            
            user_list = [user.to_dict() for user in users]
            
            return {
                "status": "success",
                "users": user_list,
                "pagination": {
                    "total": total_count,
                    "limit": limit,
                    "offset": offset,
                    "has_more": (offset + limit) < total_count
                }
            }
            
    except Exception as e:
        logger.error(f"Error listing users: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error listing users: {str(e)}")

@router.get("/search")
async def search_users(
    query: str,
    field: str = "github_username",
    limit: int = 20
):
    """Search users by various fields"""
    try:
        db = get_db_service()
        
        with db.SessionLocal() as session:
            from database.models.user_profile import UserProfile
            
            if field == "github_username":
                users = session.query(UserProfile).filter(
                    UserProfile.github_username.ilike(f"%{query}%")
                ).limit(limit).all()
            elif field == "full_name":
                users = session.query(UserProfile).filter(
                    UserProfile.full_name.ilike(f"%{query}%")
                ).limit(limit).all()
            elif field == "company":
                users = session.query(UserProfile).filter(
                    UserProfile.company.ilike(f"%{query}%")
                ).limit(limit).all()
            elif field == "university":
                users = session.query(UserProfile).filter(
                    UserProfile.university.ilike(f"%{query}%")
                ).limit(limit).all()
            elif field == "primary_language":
                users = session.query(UserProfile).filter(
                    UserProfile.primary_language.ilike(f"%{query}%")
                ).limit(limit).all()
            else:
                raise HTTPException(status_code=400, detail=f"Invalid search field: {field}")
            
            user_list = [user.to_dict() for user in users]
            
            return {
                "status": "success",
                "results": user_list,
                "query": query,
                "field": field,
                "count": len(user_list)
            }
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching users: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error searching users: {str(e)}")

@router.delete("/profile/{username}")
async def delete_user_profile(username: str):
    """Delete user profile (admin only)"""
    try:
        db = get_db_service()
        
        with db.SessionLocal() as session:
            from database.models.user_profile import UserProfile
            
            user = session.query(UserProfile).filter_by(
                github_username=username
            ).first()
            
            if user:
                session.delete(user)
                session.commit()
                
                return {
                    "status": "success",
                    "message": f"User profile deleted: {username}"
                }
            else:
                raise HTTPException(status_code=404, detail=f"User not found: {username}")
                
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting user profile: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error deleting user profile: {str(e)}")

# Additional utility endpoints

@router.get("/leaderboard")
async def get_leaderboard(
    scope: str = "global",
    scope_value: Optional[str] = None,
    limit: int = 100
):
    """Get leaderboard rankings"""
    try:
        db = get_db_service()
        
        with db.SessionLocal() as session:
            from database.models.user_profile import UserProfile
            
            query = session.query(UserProfile).filter(
                UserProfile.scan_completed == True,
                UserProfile.overall_score.isnot(None)
            )
            
            if scope == "university" and scope_value:
                query = query.filter(UserProfile.university == scope_value)
            elif scope == "district" and scope_value:
                query = query.filter(UserProfile.district == scope_value)
            elif scope == "language" and scope_value:
                query = query.filter(UserProfile.primary_language == scope_value)
            
            users = query.order_by(UserProfile.overall_score.desc()).limit(limit).all()
            
            leaderboard = []
            for rank, user in enumerate(users, 1):
                user_data = user.to_dict()
                user_data['rank'] = rank
                leaderboard.append(user_data)
            
            return {
                "status": "success",
                "leaderboard": leaderboard,
                "scope": scope,
                "scope_value": scope_value,
                "total_entries": len(leaderboard)
            }
            
    except Exception as e:
        logger.error(f"Error fetching leaderboard: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching leaderboard: {str(e)}")