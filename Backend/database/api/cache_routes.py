"""
Redis Cache Management API Routes
Phase 6.4: Cache monitoring, statistics, and management
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

cache_router = APIRouter(prefix="/cache", tags=["Redis Cache Management"])

@cache_router.get("/status")
async def get_cache_status():
    """Get Redis cache status and statistics"""
    try:
        from database.cache.redis_cache import get_redis_cache
        
        cache = get_redis_cache()
        stats = cache.get_stats()
        
        return {
            "status": "success",
            "cache_enabled": stats['enabled'],
            "statistics": stats
        }
        
    except Exception as e:
        logger.error(f"Error getting cache status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting cache status: {str(e)}")

@cache_router.get("/stats")
async def get_cache_statistics():
    """Get detailed cache statistics and performance metrics"""
    try:
        from database.cache.redis_cache import get_redis_cache
        
        cache = get_redis_cache()
        stats = cache.get_stats()
        
        return {
            "status": "success",
            "cache_statistics": {
                "performance": {
                    "hit_rate_percent": stats['hit_rate_percent'],
                    "total_requests": stats['total_requests'],
                    "hits": stats['hits'],
                    "misses": stats['misses']
                },
                "operations": {
                    "sets": stats['sets'],
                    "deletes": stats['deletes'],
                    "invalidations": stats['invalidations']
                },
                "redis_info": stats.get('redis_info', {}),
                "cache_enabled": stats['enabled']
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting cache statistics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting cache statistics: {str(e)}")

@cache_router.delete("/invalidate/user/{github_username}")
async def invalidate_user_cache(github_username: str):
    """Invalidate all cache entries for a specific user"""
    try:
        from database.cache.redis_cache import get_redis_cache
        
        cache = get_redis_cache()
        deleted_count = cache.invalidate_user_cache(github_username)
        
        return {
            "status": "success",
            "message": f"Invalidated cache for user: {github_username}",
            "deleted_entries": deleted_count
        }
        
    except Exception as e:
        logger.error(f"Error invalidating user cache: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error invalidating user cache: {str(e)}")

@cache_router.delete("/invalidate/leaderboard")
async def invalidate_leaderboard_cache():
    """Invalidate all leaderboard cache entries"""
    try:
        from database.cache.redis_cache import get_redis_cache
        
        cache = get_redis_cache()
        deleted_count = cache.invalidate_leaderboard_cache()
        
        return {
            "status": "success",
            "message": "Invalidated all leaderboard cache entries",
            "deleted_entries": deleted_count
        }
        
    except Exception as e:
        logger.error(f"Error invalidating leaderboard cache: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error invalidating leaderboard cache: {str(e)}")

@cache_router.delete("/clear")
async def clear_all_cache():
    """Clear all cache entries (use with caution)"""
    try:
        from database.cache.redis_cache import get_redis_cache
        
        cache = get_redis_cache()
        result = cache.clear_all()
        
        return {
            "status": "success" if result else "failed",
            "message": "All cache entries cleared" if result else "Failed to clear cache"
        }
        
    except Exception as e:
        logger.error(f"Error clearing cache: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error clearing cache: {str(e)}")

@cache_router.get("/key/{key}")
async def get_cache_key(key: str):
    """Get a specific cache key value"""
    try:
        from database.cache.redis_cache import get_redis_cache
        
        cache = get_redis_cache()
        value = cache.get(key)
        
        if value is not None:
            return {
                "status": "success",
                "key": key,
                "value": value,
                "found": True
            }
        else:
            return {
                "status": "success",
                "key": key,
                "value": None,
                "found": False
            }
        
    except Exception as e:
        logger.error(f"Error getting cache key: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting cache key: {str(e)}")

@cache_router.delete("/key/{key}")
async def delete_cache_key(key: str):
    """Delete a specific cache key"""
    try:
        from database.cache.redis_cache import get_redis_cache
        
        cache = get_redis_cache()
        result = cache.delete(key)
        
        return {
            "status": "success",
            "key": key,
            "deleted": result
        }
        
    except Exception as e:
        logger.error(f"Error deleting cache key: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error deleting cache key: {str(e)}")

@cache_router.post("/key/{key}")
async def set_cache_key(key: str, value: Any, ttl: int = 300):
    """Set a cache key with value and TTL"""
    try:
        from database.cache.redis_cache import get_redis_cache
        
        cache = get_redis_cache()
        result = cache.set(key, value, ttl)
        
        return {
            "status": "success" if result else "failed",
            "key": key,
            "ttl_seconds": ttl,
            "set": result
        }
        
    except Exception as e:
        logger.error(f"Error setting cache key: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error setting cache key: {str(e)}")

@cache_router.get("/health")
async def cache_health_check():
    """Check cache system health"""
    try:
        from database.cache.redis_cache import get_redis_cache
        
        cache = get_redis_cache()
        
        if not cache.redis_client:
            return {
                "status": "warning",
                "health": "disabled",
                "message": "Redis cache is disabled or not connected"
            }
        
        # Test cache operations
        test_key = "health_check_test"
        test_value = {"test": True, "timestamp": "2024-01-01T00:00:00Z"}
        
        # Test set
        set_result = cache.set(test_key, test_value, 60)
        if not set_result:
            return {
                "status": "error",
                "health": "unhealthy",
                "message": "Failed to set test cache key"
            }
        
        # Test get
        get_result = cache.get(test_key)
        if get_result != test_value:
            return {
                "status": "error",
                "health": "unhealthy",
                "message": "Cache get/set mismatch"
            }
        
        # Test delete
        delete_result = cache.delete(test_key)
        if not delete_result:
            return {
                "status": "warning",
                "health": "degraded",
                "message": "Cache operations work but delete failed"
            }
        
        stats = cache.get_stats()
        
        return {
            "status": "success",
            "health": "healthy",
            "message": "All cache operations working correctly",
            "statistics": {
                "hit_rate_percent": stats['hit_rate_percent'],
                "total_requests": stats['total_requests'],
                "redis_connected": stats['enabled']
            }
        }
        
    except Exception as e:
        logger.error(f"Cache health check failed: {str(e)}")
        return {
            "status": "error",
            "health": "unhealthy",
            "message": f"Cache health check failed: {str(e)}"
        }

@cache_router.get("/performance")
async def get_cache_performance_metrics():
    """Get cache performance metrics and recommendations"""
    try:
        from database.cache.redis_cache import get_redis_cache
        
        cache = get_redis_cache()
        stats = cache.get_stats()
        
        # Calculate performance metrics
        hit_rate = stats['hit_rate_percent']
        total_requests = stats['total_requests']
        
        # Performance recommendations
        recommendations = []
        if hit_rate < 50:
            recommendations.append("Low cache hit rate - consider increasing TTL values")
        if hit_rate > 95:
            recommendations.append("Very high hit rate - cache is working optimally")
        if total_requests < 100:
            recommendations.append("Low cache usage - ensure caching is properly implemented")
        
        performance_grade = "A" if hit_rate > 80 else "B" if hit_rate > 60 else "C" if hit_rate > 40 else "D"
        
        return {
            "status": "success",
            "performance_metrics": {
                "hit_rate_percent": hit_rate,
                "performance_grade": performance_grade,
                "total_requests": total_requests,
                "cache_efficiency": "high" if hit_rate > 70 else "medium" if hit_rate > 50 else "low",
                "recommendations": recommendations
            },
            "detailed_stats": stats
        }
        
    except Exception as e:
        logger.error(f"Error getting cache performance metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting cache performance metrics: {str(e)}")

@cache_router.post("/warmup")
async def warmup_cache():
    """Warm up cache with frequently accessed data"""
    try:
        from database.services.database_service import get_db_service
        from database.cache.redis_cache import get_cached_db_service
        
        db = get_db_service()
        cached_db = get_cached_db_service(db)
        
        # Warm up with database stats (most frequently accessed)
        stats = cached_db.get_database_stats()
        
        # Warm up with top leaderboard entries
        global_leaderboard = cached_db.get_leaderboard('global', limit=50)
        
        warmed_items = 2
        
        return {
            "status": "success",
            "message": f"Cache warmed up with {warmed_items} frequently accessed items",
            "warmed_items": [
                "database_stats",
                "global_leaderboard_top_50"
            ]
        }
        
    except Exception as e:
        logger.error(f"Error warming up cache: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error warming up cache: {str(e)}")

@cache_router.get("/config")
async def get_cache_configuration():
    """Get current cache configuration"""
    try:
        from database.cache.redis_cache import get_redis_cache
        
        cache = get_redis_cache()
        
        config = {
            "redis_connected": cache.redis_client is not None,
            "connection_pool_size": cache.pool.max_connections if cache.pool else 0,
            "default_ttl_seconds": 300,  # Default TTL used in cached methods
            "cache_patterns": {
                "user_profiles": "user_profile:{username}:sensitive_{bool}",
                "user_rankings": "user_rankings:{username}",
                "leaderboards": "leaderboard:{scope}:{scope_value}:{limit}:{offset}",
                "database_stats": "database_stats",
                "recruiter_searches": "recruiter_search:{filters_hash}"
            }
        }
        
        return {
            "status": "success",
            "cache_configuration": config
        }
        
    except Exception as e:
        logger.error(f"Error getting cache configuration: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting cache configuration: {str(e)}")