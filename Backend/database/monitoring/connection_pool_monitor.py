"""
Connection Pool Monitoring and Optimization for BroskiesHub V3
Phase 6.2: Implements connection pool analytics, health monitoring, and optimization
"""

import logging
import threading
import time
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
from collections import deque, defaultdict
from dataclasses import dataclass, asdict
from sqlalchemy.pool import Pool
from sqlalchemy.engine import Engine
from sqlalchemy import event
import statistics

logger = logging.getLogger(__name__)

@dataclass
class ConnectionEvent:
    """Connection pool event data structure"""
    event_type: str  # 'checkout', 'checkin', 'connect', 'disconnect', 'invalidate'
    timestamp: datetime
    connection_id: str
    pool_size: int
    checked_out: int
    checked_in: int
    overflow: int
    invalid: int
    duration: Optional[float] = None  # For checkout/checkin duration
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data

@dataclass
class PoolHealthMetrics:
    """Connection pool health metrics"""
    pool_utilization: float  # Percentage of pool in use
    avg_checkout_time: float  # Average time to get connection
    avg_connection_lifetime: float  # Average connection lifetime
    connection_failures: int  # Failed connection attempts
    pool_exhaustion_events: int  # Times pool was exhausted
    leak_detection_count: int  # Potential connection leaks
    health_score: float  # Overall health score (0-100)
    status: str  # 'healthy', 'warning', 'critical'
    recommendations: List[str]  # Optimization recommendations

class ConnectionPoolMonitor:
    """
    Comprehensive connection pool monitoring and optimization system
    Phase 6.2: Connection pool configuration and monitoring
    """
    
    def __init__(self, engine: Engine):
        self.engine = engine
        self.pool = engine.pool
        
        # Event tracking
        self.connection_events: deque = deque(maxlen=5000)  # Keep last 5k events
        self.checkout_times: Dict[str, float] = {}  # Track checkout start times
        self.connection_lifetimes: Dict[str, float] = {}  # Track connection creation times
        
        # Statistics
        self.pool_stats = {
            'total_connections_created': 0,
            'total_checkouts': 0,
            'total_checkins': 0,
            'total_invalidations': 0,
            'total_failures': 0,
            'pool_exhaustion_count': 0,
            'potential_leaks': 0,
            'start_time': datetime.utcnow()
        }
        
        # Health monitoring
        self.health_thresholds = {
            'high_utilization': 0.8,  # 80% pool utilization
            'slow_checkout': 0.1,     # 100ms checkout time
            'short_lifetime': 60,     # 60 seconds connection lifetime
            'leak_threshold': 300     # 5 minutes without checkin
        }
        
        # Thread safety
        self._lock = threading.Lock()
        self._monitoring_enabled = True
        
        # Set up event listeners
        self._setup_pool_events()
        
        logger.info("🔍 Connection Pool Monitor initialized")
    
    def _setup_pool_events(self):
        """Set up SQLAlchemy pool event listeners"""
        
        @event.listens_for(self.pool, "connect")
        def on_connect(dbapi_conn, connection_record):
            """Track new connection creation"""
            connection_id = str(id(connection_record))
            
            with self._lock:
                self.pool_stats['total_connections_created'] += 1
                self.connection_lifetimes[connection_id] = time.time()
                
                self._record_event(
                    event_type='connect',
                    connection_id=connection_id,
                    duration=None
                )
        
        @event.listens_for(self.pool, "checkout")
        def on_checkout(dbapi_conn, connection_record, connection_proxy):
            """Track connection checkout"""
            connection_id = str(id(connection_record))
            checkout_start = time.time()
            
            with self._lock:
                self.pool_stats['total_checkouts'] += 1
                self.checkout_times[connection_id] = checkout_start
                
                # Check for pool exhaustion
                if self.pool.checkedout() >= self.pool.size() + self.pool.overflow():
                    self.pool_stats['pool_exhaustion_count'] += 1
                
                self._record_event(
                    event_type='checkout',
                    connection_id=connection_id,
                    duration=None
                )
        
        @event.listens_for(self.pool, "checkin")
        def on_checkin(dbapi_conn, connection_record):
            """Track connection checkin"""
            connection_id = str(id(connection_record))
            checkin_time = time.time()
            
            with self._lock:
                self.pool_stats['total_checkins'] += 1
                
                # Calculate checkout duration
                checkout_duration = None
                if connection_id in self.checkout_times:
                    checkout_duration = checkin_time - self.checkout_times[connection_id]
                    del self.checkout_times[connection_id]
                
                self._record_event(
                    event_type='checkin',
                    connection_id=connection_id,
                    duration=checkout_duration
                )
        
        @event.listens_for(self.pool, "invalidate")
        def on_invalidate(dbapi_conn, connection_record, exception):
            """Track connection invalidation"""
            connection_id = str(id(connection_record))
            
            with self._lock:
                self.pool_stats['total_invalidations'] += 1
                
                # Clean up tracking data
                self.checkout_times.pop(connection_id, None)
                self.connection_lifetimes.pop(connection_id, None)
                
                self._record_event(
                    event_type='invalidate',
                    connection_id=connection_id,
                    error=str(exception) if exception else None
                )
        
        logger.info("🔧 Connection pool event listeners configured")
    
    def _record_event(self, event_type: str, connection_id: str, 
                     duration: Optional[float] = None, error: Optional[str] = None):
        """Record a connection pool event"""
        if not self._monitoring_enabled:
            return
        
        event = ConnectionEvent(
            event_type=event_type,
            timestamp=datetime.utcnow(),
            connection_id=connection_id,
            pool_size=self.pool.size(),
            checked_out=self.pool.checkedout(),
            checked_in=self.pool.checkedin(),
            overflow=self.pool.overflow(),
            invalid=0,  # Invalid connections are not directly accessible in QueuePool
            duration=duration,
            error=error
        )
        
        self.connection_events.append(event)
    
    def get_pool_status(self) -> Dict[str, Any]:
        """Get current connection pool status"""
        with self._lock:
            return {
                'pool_size': self.pool.size(),
                'max_overflow': self.pool.overflow(),
                'checked_out': self.pool.checkedout(),
                'checked_in': self.pool.checkedin(),
                'overflow_count': self.pool.overflow(),
                'invalid_count': 0,  # Invalid connections are not directly accessible in QueuePool
                'total_size': self.pool.size() + self.pool.overflow(),
                'utilization_percentage': (self.pool.checkedout() / max(1, self.pool.size())) * 100,
                'pool_exhausted': self.pool.checkedout() >= (self.pool.size() + self.pool.overflow())
            }
    
    def get_pool_statistics(self) -> Dict[str, Any]:
        """Get comprehensive pool statistics"""
        with self._lock:
            current_time = datetime.utcnow()
            uptime = (current_time - self.pool_stats['start_time']).total_seconds()
            
            # Calculate rates
            connections_per_second = self.pool_stats['total_connections_created'] / max(1, uptime)
            checkouts_per_second = self.pool_stats['total_checkouts'] / max(1, uptime)
            
            # Calculate average checkout time
            recent_events = [e for e in self.connection_events 
                           if e.event_type == 'checkin' and e.duration is not None]
            
            if recent_events:
                checkout_times = [e.duration for e in recent_events[-100:]]  # Last 100 checkins
                avg_checkout_time = statistics.mean(checkout_times)
                max_checkout_time = max(checkout_times)
                min_checkout_time = min(checkout_times)
            else:
                avg_checkout_time = max_checkout_time = min_checkout_time = 0.0
            
            # Calculate connection lifetimes
            current_time_ts = time.time()
            active_lifetimes = [
                current_time_ts - create_time 
                for create_time in self.connection_lifetimes.values()
            ]
            
            avg_connection_lifetime = statistics.mean(active_lifetimes) if active_lifetimes else 0.0
            
            return {
                'uptime_seconds': uptime,
                'total_connections_created': self.pool_stats['total_connections_created'],
                'total_checkouts': self.pool_stats['total_checkouts'],
                'total_checkins': self.pool_stats['total_checkins'],
                'total_invalidations': self.pool_stats['total_invalidations'],
                'pool_exhaustion_count': self.pool_stats['pool_exhaustion_count'],
                'potential_leaks': self.pool_stats['potential_leaks'],
                'connections_per_second': connections_per_second,
                'checkouts_per_second': checkouts_per_second,
                'avg_checkout_time_ms': avg_checkout_time * 1000,
                'max_checkout_time_ms': max_checkout_time * 1000,
                'min_checkout_time_ms': min_checkout_time * 1000,
                'avg_connection_lifetime_seconds': avg_connection_lifetime,
                'active_connections': len(self.connection_lifetimes),
                'events_recorded': len(self.connection_events)
            }
    
    def detect_connection_leaks(self) -> List[Dict[str, Any]]:
        """Detect potential connection leaks"""
        current_time = time.time()
        leak_threshold = self.health_thresholds['leak_threshold']
        
        potential_leaks = []
        
        with self._lock:
            for connection_id, checkout_time in self.checkout_times.items():
                time_checked_out = current_time - checkout_time
                
                if time_checked_out > leak_threshold:
                    potential_leaks.append({
                        'connection_id': connection_id,
                        'checked_out_duration': time_checked_out,
                        'checkout_time': datetime.fromtimestamp(checkout_time).isoformat(),
                        'severity': 'critical' if time_checked_out > leak_threshold * 2 else 'warning'
                    })
            
            # Update leak count
            self.pool_stats['potential_leaks'] = len(potential_leaks)
        
        return potential_leaks
    
    def get_pool_health(self) -> PoolHealthMetrics:
        """Analyze pool health and generate recommendations"""
        pool_status = self.get_pool_status()
        pool_stats = self.get_pool_statistics()
        potential_leaks = self.detect_connection_leaks()
        
        # Calculate health metrics
        utilization = pool_status['utilization_percentage']
        avg_checkout_time = pool_stats['avg_checkout_time_ms'] / 1000.0
        avg_lifetime = pool_stats['avg_connection_lifetime_seconds']
        failures = pool_stats['total_invalidations']
        exhaustion_events = pool_stats['pool_exhaustion_count']
        leak_count = len(potential_leaks)
        
        # Calculate health score (0-100)
        health_score = 100.0
        recommendations = []
        
        # Utilization scoring
        if utilization > 90:
            health_score -= 30
            recommendations.append("🚨 Pool utilization is critically high (>90%). Consider increasing pool_size.")
        elif utilization > self.health_thresholds['high_utilization'] * 100:
            health_score -= 15
            recommendations.append("⚠️ Pool utilization is high. Monitor for potential bottlenecks.")
        
        # Checkout time scoring
        if avg_checkout_time > self.health_thresholds['slow_checkout'] * 2:
            health_score -= 20
            recommendations.append("🐌 Connection checkout time is very slow. Check database connectivity.")
        elif avg_checkout_time > self.health_thresholds['slow_checkout']:
            health_score -= 10
            recommendations.append("⏱️ Connection checkout time is elevated. Monitor database performance.")
        
        # Connection lifetime scoring
        if avg_lifetime < self.health_thresholds['short_lifetime']:
            health_score -= 15
            recommendations.append("🔄 Connections have short lifetimes. Check for connection instability.")
        
        # Failure scoring
        if failures > 10:
            health_score -= 25
            recommendations.append("❌ High number of connection failures. Investigate database issues.")
        elif failures > 5:
            health_score -= 10
            recommendations.append("⚠️ Some connection failures detected. Monitor database health.")
        
        # Pool exhaustion scoring
        if exhaustion_events > 5:
            health_score -= 20
            recommendations.append("📊 Pool exhaustion events detected. Consider increasing max_overflow.")
        
        # Leak detection scoring
        if leak_count > 5:
            health_score -= 30
            recommendations.append("🚨 Multiple potential connection leaks detected. Review connection handling.")
        elif leak_count > 0:
            health_score -= 15
            recommendations.append("⚠️ Potential connection leaks detected. Monitor connection usage.")
        
        # Determine status
        if health_score >= 80:
            status = 'healthy'
        elif health_score >= 60:
            status = 'warning'
        else:
            status = 'critical'
        
        # Add positive recommendations
        if not recommendations:
            recommendations.append("✅ Connection pool is operating optimally.")
        
        return PoolHealthMetrics(
            pool_utilization=utilization,
            avg_checkout_time=avg_checkout_time,
            avg_connection_lifetime=avg_lifetime,
            connection_failures=failures,
            pool_exhaustion_events=exhaustion_events,
            leak_detection_count=leak_count,
            health_score=max(0, health_score),
            status=status,
            recommendations=recommendations
        )
    
    def get_optimization_recommendations(self) -> Dict[str, Any]:
        """Get detailed optimization recommendations"""
        pool_health = self.get_pool_health()
        pool_status = self.get_pool_status()
        pool_stats = self.get_pool_statistics()
        
        recommendations = {
            'current_config': {
                'pool_size': self.pool.size(),
                'max_overflow': self.pool.overflow(),
                'pool_pre_ping': getattr(self.engine, 'pool_pre_ping', False),
                'pool_recycle': getattr(self.engine, 'pool_recycle', -1)
            },
            'recommended_config': {},
            'optimization_actions': [],
            'monitoring_alerts': []
        }
        
        # Pool size recommendations
        if pool_health.pool_utilization > 85:
            new_pool_size = int(self.pool.size() * 1.5)
            recommendations['recommended_config']['pool_size'] = new_pool_size
            recommendations['optimization_actions'].append(
                f"Increase pool_size from {self.pool.size()} to {new_pool_size}"
            )
        
        # Overflow recommendations
        if pool_health.pool_exhaustion_events > 3:
            new_overflow = max(10, int(self.pool.overflow() * 1.5))
            recommendations['recommended_config']['max_overflow'] = new_overflow
            recommendations['optimization_actions'].append(
                f"Increase max_overflow from {self.pool.overflow()} to {new_overflow}"
            )
        
        # Connection lifetime recommendations
        if pool_health.avg_connection_lifetime < 60:
            recommendations['recommended_config']['pool_recycle'] = 3600
            recommendations['optimization_actions'].append(
                "Set pool_recycle to 3600 seconds to improve connection stability"
            )
        
        # Pre-ping recommendations
        if pool_health.connection_failures > 5:
            recommendations['recommended_config']['pool_pre_ping'] = True
            recommendations['optimization_actions'].append(
                "Enable pool_pre_ping to detect stale connections"
            )
        
        # Monitoring alerts
        if pool_health.status == 'critical':
            recommendations['monitoring_alerts'].append({
                'level': 'critical',
                'message': f"Connection pool health is critical (score: {pool_health.health_score:.1f})",
                'action_required': True
            })
        elif pool_health.status == 'warning':
            recommendations['monitoring_alerts'].append({
                'level': 'warning',
                'message': f"Connection pool needs attention (score: {pool_health.health_score:.1f})",
                'action_required': False
            })
        
        return recommendations
    
    def get_recent_events(self, limit: int = 100, event_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get recent connection pool events"""
        with self._lock:
            events = list(self.connection_events)
            
            if event_type:
                events = [e for e in events if e.event_type == event_type]
            
            # Sort by timestamp (most recent first)
            events.sort(key=lambda x: x.timestamp, reverse=True)
            
            return [event.to_dict() for event in events[:limit]]
    
    def reset_statistics(self):
        """Reset pool monitoring statistics"""
        with self._lock:
            self.connection_events.clear()
            self.checkout_times.clear()
            self.connection_lifetimes.clear()
            
            self.pool_stats = {
                'total_connections_created': 0,
                'total_checkouts': 0,
                'total_checkins': 0,
                'total_invalidations': 0,
                'total_failures': 0,
                'pool_exhaustion_count': 0,
                'potential_leaks': 0,
                'start_time': datetime.utcnow()
            }
            
            logger.info("📊 Connection pool statistics reset")
    
    def enable_monitoring(self):
        """Enable connection pool monitoring"""
        self._monitoring_enabled = True
        logger.info("✅ Connection pool monitoring enabled")
    
    def disable_monitoring(self):
        """Disable connection pool monitoring"""
        self._monitoring_enabled = False
        logger.info("⏸️ Connection pool monitoring disabled")
    
    def export_metrics(self, filepath: str):
        """Export connection pool metrics to JSON file"""
        import json
        
        export_data = {
            'pool_status': self.get_pool_status(),
            'pool_statistics': self.get_pool_statistics(),
            'pool_health': asdict(self.get_pool_health()),
            'optimization_recommendations': self.get_optimization_recommendations(),
            'recent_events': self.get_recent_events(200),
            'potential_leaks': self.detect_connection_leaks(),
            'export_timestamp': datetime.utcnow().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2, default=str)
        
        logger.info(f"📁 Connection pool metrics exported to {filepath}")

# Global connection pool monitor instance
_pool_monitor: Optional[ConnectionPoolMonitor] = None

def setup_connection_pool_monitoring(engine: Engine) -> ConnectionPoolMonitor:
    """Set up connection pool monitoring for an engine"""
    global _pool_monitor
    _pool_monitor = ConnectionPoolMonitor(engine)
    return _pool_monitor

def get_connection_pool_monitor() -> Optional[ConnectionPoolMonitor]:
    """Get the global connection pool monitor instance"""
    return _pool_monitor