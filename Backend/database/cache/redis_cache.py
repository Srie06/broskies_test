"""
Redis Caching System for BroskiesHub V3
Phase 6.4: Query result caching with TTL and invalidation
"""

import redis
import json
import logging
from typing import Dict, Any, Optional, List, Union
from datetime import datetime, timedelta
import hashlib
import pickle
from functools import wraps

logger = logging.getLogger(__name__)

class RedisCache:
    """Redis-based caching system with TTL and invalidation"""
    
    def __init__(self, redis_url: str = "redis://localhost:6379/0", pool_size: int = 10):
        try:
            # Create connection pool
            self.pool = redis.ConnectionPool.from_url(
                redis_url,
                max_connections=pool_size,
                decode_responses=True
            )
            self.redis_client = redis.Redis(connection_pool=self.pool)
            
            # Test connection
            self.redis_client.ping()
            
            # Cache statistics
            self.stats = {
                'hits': 0,
                'misses': 0,
                'sets': 0,
                'deletes': 0,
                'invalidations': 0
            }
            
            logger.info(f"🔄 Redis cache initialized: {redis_url}")
            
        except redis.ConnectionError as e:
            logger.warning(f"⚠️ Redis connection failed: {str(e)}. Falling back to no-cache mode.")
            self.redis_client = None
            self.pool = None
    
    def _generate_key(self, prefix: str, *args, **kwargs) -> str:
        """Generate cache key from function arguments"""
        # Create a unique key from arguments
        key_data = f"{prefix}:{str(args)}:{str(sorted(kwargs.items()))}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if not self.redis_client:
            return None
        
        try:
            value = self.redis_client.get(key)
            if value:
                self.stats['hits'] += 1
                # Try JSON first, then pickle for complex objects
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return pickle.loads(value.encode('latin1'))
            else:
                self.stats['misses'] += 1
                return None
                
        except Exception as e:
            logger.error(f"❌ Cache get error for key {key}: {str(e)}")
            self.stats['misses'] += 1
            return None
    
    def set(self, key: str, value: Any, ttl: int = 300) -> bool:
        """Set value in cache with TTL (seconds)"""
        if not self.redis_client:
            return False
        
        try:
            # Try JSON first, then pickle for complex objects
            try:
                serialized_value = json.dumps(value)
            except (TypeError, ValueError):
                serialized_value = pickle.dumps(value).decode('latin1')
            
            result = self.redis_client.setex(key, ttl, serialized_value)
            if result:
                self.stats['sets'] += 1
            return result
            
        except Exception as e:
            logger.error(f"❌ Cache set error for key {key}: {str(e)}")
            return False
    
    def delete(self, key: str) -> bool:
        """Delete key from cache"""
        if not self.redis_client:
            return False
        
        try:
            result = self.redis_client.delete(key)
            if result:
                self.stats['deletes'] += 1
            return bool(result)
            
        except Exception as e:
            logger.error(f"❌ Cache delete error for key {key}: {str(e)}")
            return False
    
    def delete_pattern(self, pattern: str) -> int:
        """Delete all keys matching pattern"""
        if not self.redis_client:
            return 0
        
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                deleted = self.redis_client.delete(*keys)
                self.stats['deletes'] += deleted
                return deleted
            return 0
            
        except Exception as e:
            logger.error(f"❌ Cache delete pattern error for {pattern}: {str(e)}")
            return 0
    
    def invalidate_user_cache(self, github_username: str):
        """Invalidate all cache entries for a specific user"""
        patterns = [
            f"profile:{github_username}:*",
            f"rankings:{github_username}:*",
            f"user_profile:{github_username}",
            f"user_rankings:{github_username}"
        ]
        
        total_deleted = 0
        for pattern in patterns:
            deleted = self.delete_pattern(pattern)
            total_deleted += deleted
        
        self.stats['invalidations'] += 1
        logger.info(f"🗑️ Invalidated {total_deleted} cache entries for user: {github_username}")
        
        return total_deleted
    
    def invalidate_leaderboard_cache(self):
        """Invalidate all leaderboard cache entries"""
        patterns = [
            "leaderboard:*",
            "stats:*"
        ]
        
        total_deleted = 0
        for pattern in patterns:
            deleted = self.delete_pattern(pattern)
            total_deleted += deleted
        
        self.stats['invalidations'] += 1
        logger.info(f"🗑️ Invalidated {total_deleted} leaderboard cache entries")
        
        return total_deleted
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_requests = self.stats['hits'] + self.stats['misses']
        hit_rate = (self.stats['hits'] / max(total_requests, 1)) * 100
        
        cache_info = {}
        if self.redis_client:
            try:
                info = self.redis_client.info()
                cache_info = {
                    'connected_clients': info.get('connected_clients', 0),
                    'used_memory': info.get('used_memory_human', '0B'),
                    'keyspace_hits': info.get('keyspace_hits', 0),
                    'keyspace_misses': info.get('keyspace_misses', 0),
                    'total_commands_processed': info.get('total_commands_processed', 0)
                }
            except Exception as e:
                logger.error(f"❌ Failed to get Redis info: {str(e)}")
        
        return {
            'enabled': self.redis_client is not None,
            'hits': self.stats['hits'],
            'misses': self.stats['misses'],
            'sets': self.stats['sets'],
            'deletes': self.stats['deletes'],
            'invalidations': self.stats['invalidations'],
            'hit_rate_percent': round(hit_rate, 2),
            'total_requests': total_requests,
            'redis_info': cache_info
        }
    
    def clear_all(self) -> bool:
        """Clear all cache entries (use with caution)"""
        if not self.redis_client:
            return False
        
        try:
            result = self.redis_client.flushdb()
            logger.warning("🗑️ All cache entries cleared")
            return result
            
        except Exception as e:
            logger.error(f"❌ Failed to clear cache: {str(e)}")
            return False

class CachedDatabaseService:
    """Database service wrapper with Redis caching"""
    
    def __init__(self, db_service, cache: RedisCache):
        self.db_service = db_service
        self.cache = cache
        logger.info("🔄 Cached database service initialized")
    
    def get_user_profile(self, github_username: str, include_sensitive: bool = False) -> Optional[Dict[str, Any]]:
        """Get user profile with caching (TTL: 5 minutes)"""
        cache_key = f"user_profile:{github_username}:sensitive_{include_sensitive}"
        
        # Try cache first
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            logger.debug(f"📋 Cache hit for profile: {github_username}")
            return cached_result
        
        # Cache miss - fetch from database
        logger.debug(f"💾 Cache miss for profile: {github_username}")
        result = self.db_service.get_user_profile(github_username, include_sensitive)
        
        if result:
            # Cache for 5 minutes
            self.cache.set(cache_key, result, ttl=300)
        
        return result
    
    def get_user_rankings(self, github_username: str) -> Optional[Dict[str, Any]]:
        """Get user rankings with caching (TTL: 5 minutes)"""
        cache_key = f"user_rankings:{github_username}"
        
        # Try cache first
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            logger.debug(f"📋 Cache hit for rankings: {github_username}")
            return cached_result
        
        # Cache miss - fetch from database
        logger.debug(f"💾 Cache miss for rankings: {github_username}")
        result = self.db_service.get_user_rankings(github_username)
        
        if result:
            # Cache for 5 minutes
            self.cache.set(cache_key, result, ttl=300)
        
        return result
    
    def get_leaderboard(self, scope: str = 'global', scope_value: Optional[str] = None, 
                       limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get leaderboard with caching (TTL: 5 minutes)"""
        cache_key = f"leaderboard:{scope}:{scope_value}:{limit}:{offset}"
        
        # Try cache first
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            logger.debug(f"📋 Cache hit for leaderboard: {scope}")
            return cached_result
        
        # Cache miss - fetch from database
        logger.debug(f"💾 Cache miss for leaderboard: {scope}")
        result = self.db_service.get_leaderboard(scope, scope_value, limit, offset)
        
        if result:
            # Cache for 5 minutes
            self.cache.set(cache_key, result, ttl=300)
        
        return result
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database stats with caching (TTL: 15 minutes)"""
        cache_key = "database_stats"
        
        # Try cache first
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            logger.debug("📋 Cache hit for database stats")
            return cached_result
        
        # Cache miss - fetch from database
        logger.debug("💾 Cache miss for database stats")
        result = self.db_service.get_database_stats()
        
        if result:
            # Cache for 15 minutes
            self.cache.set(cache_key, result, ttl=900)
        
        return result
    
    def search_recruiter_candidates(self, university: Optional[str] = None, district: Optional[str] = None,
                                  work_status: Optional[str] = None, primary_language: Optional[str] = None,
                                  min_score: float = 0, graduation_year: Optional[int] = None,
                                  limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """Search recruiter candidates with caching (TTL: 10 minutes)"""
        cache_key = f"recruiter_search:{university}:{district}:{work_status}:{primary_language}:{min_score}:{graduation_year}:{limit}:{offset}"
        
        # Try cache first
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            logger.debug("📋 Cache hit for recruiter search")
            return cached_result
        
        # Cache miss - fetch from database
        logger.debug("💾 Cache miss for recruiter search")
        result = self.db_service.search_recruiter_candidates(
            university, district, work_status, primary_language, 
            min_score, graduation_year, limit, offset
        )
        
        if result:
            # Cache for 10 minutes
            self.cache.set(cache_key, result, ttl=600)
        
        return result
    
    def save_user_to_db(self, analysis_results: Dict[str, Any]) -> bool:
        """Save user with cache invalidation"""
        result = self.db_service.save_user_to_db(analysis_results)
        
        if result:
            # Invalidate user-specific cache
            username = analysis_results.get('username')
            if username:
                self.cache.invalidate_user_cache(username)
            
            # Invalidate leaderboard cache since rankings may change
            self.cache.invalidate_leaderboard_cache()
        
        return result
    
    def update_profile_completion(self, github_username: str, profile_data: Dict[str, Any]) -> bool:
        """Update profile with cache invalidation"""
        result = self.db_service.update_profile_completion(github_username, profile_data)
        
        if result:
            # Invalidate user-specific cache
            self.cache.invalidate_user_cache(github_username)
            
            # Invalidate leaderboard cache if profile affects rankings
            if any(key in profile_data for key in ['university', 'district', 'work_status']):
                self.cache.invalidate_leaderboard_cache()
        
        return result
    
    # Pass-through methods that don't need caching
    def validate_analysis_data(self, analysis_results: Dict[str, Any]) -> None:
        return self.db_service.validate_analysis_data(analysis_results)
    
    def test_connection(self):
        return self.db_service.test_connection()
    
    def create_tables(self):
        return self.db_service.create_tables()
    
    # Performance monitoring methods (pass-through)
    def get_performance_metrics(self):
        return self.db_service.get_performance_metrics()
    
    def get_query_performance(self):
        return self.db_service.get_query_performance()
    
    def get_slow_queries(self, limit: int = 50):
        return self.db_service.get_slow_queries(limit)
    
    def get_query_statistics(self, limit: int = 20):
        return self.db_service.get_query_statistics(limit)
    
    def get_optimization_recommendations(self):
        return self.db_service.get_optimization_recommendations()
    
    def get_real_time_metrics(self):
        return self.db_service.get_real_time_metrics()
    
    def reset_performance_stats(self):
        return self.db_service.reset_performance_stats()
    
    def export_performance_metrics(self, filepath: str):
        return self.db_service.export_performance_metrics(filepath)
    
    # Connection pool monitoring methods (pass-through)
    def get_connection_pool_status(self):
        return self.db_service.get_connection_pool_status()
    
    def get_connection_pool_statistics(self):
        return self.db_service.get_connection_pool_statistics()
    
    def get_connection_pool_health(self):
        return self.db_service.get_connection_pool_health()
    
    def detect_connection_leaks(self):
        return self.db_service.detect_connection_leaks()
    
    def get_pool_optimization_recommendations(self):
        return self.db_service.get_pool_optimization_recommendations()
    
    def run_connection_pool_load_test(self, concurrent_connections: int = 20, duration: int = 30):
        return self.db_service.run_connection_pool_load_test(concurrent_connections, duration)
    
    def analyze_pool_performance(self):
        return self.db_service.analyze_pool_performance()
    
    def find_optimal_pool_configuration(self):
        return self.db_service.find_optimal_pool_configuration()
    
    def simulate_pool_configuration(self, pool_size: int, max_overflow: int):
        return self.db_service.simulate_pool_configuration(pool_size, max_overflow)
    
    def export_pool_metrics(self, filepath: str):
        return self.db_service.export_pool_metrics(filepath)
    
    def reset_pool_statistics(self):
        return self.db_service.reset_pool_statistics()

def cache_result(ttl: int = 300, key_prefix: str = ""):
    """Decorator for caching function results"""
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            if hasattr(self, 'cache') and self.cache.redis_client:
                # Generate cache key
                cache_key = f"{key_prefix}:{func.__name__}:{str(args)}:{str(sorted(kwargs.items()))}"
                cache_key = hashlib.md5(cache_key.encode()).hexdigest()
                
                # Try cache first
                cached_result = self.cache.get(cache_key)
                if cached_result is not None:
                    return cached_result
                
                # Cache miss - execute function
                result = func(self, *args, **kwargs)
                
                if result is not None:
                    self.cache.set(cache_key, result, ttl)
                
                return result
            else:
                # No cache available - execute function directly
                return func(self, *args, **kwargs)
        
        return wrapper
    return decorator

# Global cache instance
_cache_instance = None

def get_redis_cache(redis_url: str = "redis://localhost:6379/0") -> RedisCache:
    """Get or create Redis cache instance"""
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = RedisCache(redis_url)
    return _cache_instance

def get_cached_db_service(db_service, redis_url: str = "redis://localhost:6379/0") -> CachedDatabaseService:
    """Get cached database service wrapper"""
    cache = get_redis_cache(redis_url)
    return CachedDatabaseService(db_service, cache)