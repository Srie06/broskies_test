"""
Production Health Checks and Status Endpoints for BroskiesHub V3
Phase 10.1: Comprehensive health monitoring and status reporting
"""

import time
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from enum import Enum

logger = logging.getLogger(__name__)

class HealthStatus(Enum):
    """Health status levels"""
    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"
    UNKNOWN = "unknown"

@dataclass
class HealthCheck:
    """Individual health check result"""
    name: str
    status: HealthStatus
    message: str
    response_time_ms: float
    timestamp: str
    details: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        result = asdict(self)
        result['status'] = self.status.value
        return result

class ProductionHealthChecker:
    """Production health checker with comprehensive monitoring"""
    
    def __init__(self, db_service, cache_service=None, maintenance_scheduler=None):
        self.db_service = db_service
        self.cache_service = cache_service
        self.maintenance_scheduler = maintenance_scheduler
        self.health_history = []
    
    def check_health(self) -> Dict[str, Any]:
        """Run comprehensive health check"""
        start_time = time.time()
        
        try:
            # Test database connection
            db_success, db_message = self.db_service.test_connection()
            
            if db_success:
                status = "healthy"
                message = "All systems operational"
            else:
                status = "critical"
                message = f"Database connection failed: {db_message}"
            
            result = {
                'status': status,
                'message': message,
                'timestamp': datetime.utcnow().isoformat(),
                'response_time_ms': round((time.time() - start_time) * 1000, 2),
                'checks': {
                    'database': {
                        'status': 'healthy' if db_success else 'critical',
                        'message': db_message
                    }
                }
            }
            
            # Add cache check if available
            if self.cache_service:
                try:
                    cache_stats = self.cache_service.get_stats()
                    result['checks']['cache'] = {
                        'status': 'healthy' if cache_stats.get('enabled') else 'warning',
                        'hit_rate': cache_stats.get('hit_rate_percent', 0)
                    }
                except Exception as e:
                    result['checks']['cache'] = {
                        'status': 'warning',
                        'message': str(e)
                    }
            
            # Add maintenance check if available
            if self.maintenance_scheduler:
                try:
                    scheduler_status = self.maintenance_scheduler.get_scheduler_status()
                    result['checks']['maintenance'] = {
                        'status': 'healthy' if scheduler_status.get('is_running') else 'warning',
                        'running': scheduler_status.get('is_running', False)
                    }
                except Exception as e:
                    result['checks']['maintenance'] = {
                        'status': 'warning',
                        'message': str(e)
                    }
            
            return result
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Health check failed: {str(e)}',
                'timestamp': datetime.utcnow().isoformat(),
                'response_time_ms': round((time.time() - start_time) * 1000, 2)
            }
    
    def get_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get health check history"""
        return self.health_history[-limit:] if self.health_history else []
    
    def get_trends(self) -> Dict[str, Any]:
        """Get health trends"""
        if not self.health_history:
            return {'message': 'No health history available'}
        
        return {
            'total_checks': len(self.health_history),
            'latest_status': self.health_history[-1].get('status', 'unknown'),
            'timestamp': datetime.utcnow().isoformat()
        }

# Global health checker instance
_health_checker = None

def get_health_checker(db_service=None, cache_service=None, maintenance_scheduler=None) -> ProductionHealthChecker:
    """Get or create health checker instance"""
    global _health_checker
    if _health_checker is None and db_service:
        _health_checker = ProductionHealthChecker(db_service, cache_service, maintenance_scheduler)
    return _health_checker