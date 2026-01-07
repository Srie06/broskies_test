"""
Query Performance Monitoring System for BroskiesHub V3
Phase 6.1: Implements comprehensive query performance tracking and analysis
"""

import time
import logging
import threading
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime, timedelta
from collections import defaultdict, deque
from dataclasses import dataclass, asdict
from sqlalchemy import event, text
from sqlalchemy.engine import Engine
from sqlalchemy.pool import Pool
import json
import statistics

logger = logging.getLogger(__name__)

@dataclass
class QueryMetrics:
    """Query performance metrics data structure"""
    query_hash: str
    query_text: str
    execution_time: float
    timestamp: datetime
    connection_id: Optional[str] = None
    rows_affected: Optional[int] = None
    query_plan: Optional[str] = None
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data

@dataclass
class QueryStats:
    """Aggregated query statistics"""
    query_hash: str
    query_pattern: str
    total_executions: int
    total_time: float
    avg_time: float
    min_time: float
    max_time: float
    p95_time: float
    p99_time: float
    error_count: int
    last_executed: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        data = asdict(self)
        data['last_executed'] = self.last_executed.isoformat()
        return data

class QueryPerformanceMonitor:
    """
    Comprehensive query performance monitoring system
    Phase 6.1: Query execution time tracking and slow query detection
    """
    
    def __init__(self, slow_query_threshold: float = 0.1):  # 100ms threshold
        self.slow_query_threshold = slow_query_threshold
        self.query_metrics: deque = deque(maxlen=10000)  # Keep last 10k queries
        self.query_stats: Dict[str, List[float]] = defaultdict(list)
        self.slow_queries: deque = deque(maxlen=1000)  # Keep last 1k slow queries
        self.query_patterns: Dict[str, str] = {}
        self.performance_stats = {
            'total_queries': 0,
            'slow_queries': 0,
            'avg_response_time': 0.0,
            'queries_per_second': 0.0,
            'start_time': datetime.utcnow(),
            'last_reset': datetime.utcnow()
        }
        self._lock = threading.Lock()
        self._enabled = True
        
        # Query pattern cache for better performance
        self._pattern_cache: Dict[str, str] = {}
        
        logger.info("🔍 Query Performance Monitor initialized")
    
    def enable(self):
        """Enable query monitoring"""
        self._enabled = True
        logger.info("✅ Query monitoring enabled")
    
    def disable(self):
        """Disable query monitoring"""
        self._enabled = False
        logger.info("⏸️ Query monitoring disabled")
    
    def _normalize_query(self, query: str) -> str:
        """Normalize query for pattern matching"""
        if query in self._pattern_cache:
            return self._pattern_cache[query]
        
        # Simple query normalization
        normalized = query.strip().upper()
        
        # Replace parameter placeholders
        import re
        normalized = re.sub(r'\$\d+', '?', normalized)  # PostgreSQL parameters
        normalized = re.sub(r':\w+', '?', normalized)   # Named parameters
        normalized = re.sub(r"'[^']*'", "'?'", normalized)  # String literals
        normalized = re.sub(r'\b\d+\b', '?', normalized)    # Numbers
        
        # Cache the result
        if len(self._pattern_cache) < 1000:  # Prevent memory bloat
            self._pattern_cache[query] = normalized
        
        return normalized
    
    def _generate_query_hash(self, query: str) -> str:
        """Generate hash for query pattern"""
        import hashlib
        pattern = self._normalize_query(query)
        return hashlib.md5(pattern.encode()).hexdigest()[:12]
    
    def record_query(self, query: str, execution_time: float, 
                    connection_id: Optional[str] = None,
                    rows_affected: Optional[int] = None,
                    error: Optional[str] = None):
        """Record query execution metrics"""
        if not self._enabled:
            return
        
        with self._lock:
            query_hash = self._generate_query_hash(query)
            timestamp = datetime.utcnow()
            
            # Create query metrics
            metrics = QueryMetrics(
                query_hash=query_hash,
                query_text=query[:500],  # Truncate long queries
                execution_time=execution_time,
                timestamp=timestamp,
                connection_id=connection_id,
                rows_affected=rows_affected,
                error=error
            )
            
            # Store metrics
            self.query_metrics.append(metrics)
            self.query_stats[query_hash].append(execution_time)
            
            # Store query pattern
            if query_hash not in self.query_patterns:
                self.query_patterns[query_hash] = self._normalize_query(query)
            
            # Track slow queries
            if execution_time > self.slow_query_threshold:
                self.slow_queries.append(metrics)
                
                # Ensure slow_queries counter is an integer
                if not isinstance(self.performance_stats['slow_queries'], int):
                    self.performance_stats['slow_queries'] = 0
                
                self.performance_stats['slow_queries'] += 1
                
                # Log slow query
                logger.warning(
                    f"🐌 Slow query detected: {execution_time:.3f}s - {query[:100]}..."
                )
            
            # Update performance stats
            # Ensure total_queries counter is an integer
            if not isinstance(self.performance_stats['total_queries'], int):
                self.performance_stats['total_queries'] = 0
            
            self.performance_stats['total_queries'] += 1
            
            # Calculate running average (simple moving average)
            if self.performance_stats['total_queries'] > 0:
                # Collect last 100 execution times from each query pattern
                all_recent_times = []
                for times in self.query_stats.values():
                    all_recent_times.extend(times[-100:])
                
                if all_recent_times:
                    total_time = sum(all_recent_times)
                    count = len(all_recent_times)
                    self.performance_stats['avg_response_time'] = total_time / count
                else:
                    self.performance_stats['avg_response_time'] = 0.0
    
    def get_slow_queries(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent slow queries"""
        with self._lock:
            return [metrics.to_dict() for metrics in list(self.slow_queries)[-limit:]]
    
    def get_query_stats(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get aggregated query statistics"""
        with self._lock:
            stats_list = []
            
            for query_hash, execution_times in self.query_stats.items():
                if not execution_times:
                    continue
                
                # Calculate statistics
                total_time = sum(execution_times)
                avg_time = statistics.mean(execution_times)
                min_time = min(execution_times)
                max_time = max(execution_times)
                
                # Calculate percentiles
                sorted_times = sorted(execution_times)
                p95_time = sorted_times[int(0.95 * len(sorted_times))] if sorted_times else 0
                p99_time = sorted_times[int(0.99 * len(sorted_times))] if sorted_times else 0
                
                # Count errors (from recent metrics)
                error_count = sum(1 for m in self.query_metrics 
                                if m.query_hash == query_hash and m.error)
                
                # Get last execution time
                last_executed = max(m.timestamp for m in self.query_metrics 
                                  if m.query_hash == query_hash)
                
                stats = QueryStats(
                    query_hash=query_hash,
                    query_pattern=self.query_patterns.get(query_hash, "Unknown"),
                    total_executions=len(execution_times),
                    total_time=total_time,
                    avg_time=avg_time,
                    min_time=min_time,
                    max_time=max_time,
                    p95_time=p95_time,
                    p99_time=p99_time,
                    error_count=error_count,
                    last_executed=last_executed
                )
                
                stats_list.append(stats.to_dict())
            
            # Sort by average execution time (slowest first)
            stats_list.sort(key=lambda x: x['avg_time'], reverse=True)
            return stats_list[:limit]
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get overall performance summary"""
        with self._lock:
            now = datetime.utcnow()
            uptime = (now - self.performance_stats['start_time']).total_seconds()
            
            # Calculate queries per second
            if uptime > 0:
                qps = self.performance_stats['total_queries'] / uptime
            else:
                qps = 0.0
            
            # Get recent query times for current metrics
            recent_times = []
            cutoff = now - timedelta(minutes=5)  # Last 5 minutes
            for metrics in self.query_metrics:
                if metrics.timestamp > cutoff:
                    recent_times.append(metrics.execution_time)
            
            current_avg = statistics.mean(recent_times) if recent_times else 0.0
            
            return {
                'total_queries': self.performance_stats['total_queries'],
                'slow_queries': self.performance_stats['slow_queries'],
                'slow_query_percentage': (
                    (self.performance_stats['slow_queries'] / 
                     max(1, self.performance_stats['total_queries'])) * 100
                ),
                'avg_response_time_ms': self.performance_stats['avg_response_time'] * 1000,
                'current_avg_response_time_ms': current_avg * 1000,
                'queries_per_second': qps,
                'slow_query_threshold_ms': self.slow_query_threshold * 1000,
                'uptime_seconds': uptime,
                'monitoring_enabled': self._enabled,
                'unique_query_patterns': len(self.query_patterns),
                'metrics_buffer_size': len(self.query_metrics),
                'slow_queries_buffer_size': len(self.slow_queries)
            }
    
    def reset_stats(self):
        """Reset all performance statistics"""
        with self._lock:
            self.query_metrics.clear()
            self.query_stats.clear()
            self.slow_queries.clear()
            self.query_patterns.clear()
            self._pattern_cache.clear()
            
            self.performance_stats = {
                'total_queries': 0,
                'slow_queries': 0,
                'avg_response_time': 0.0,
                'queries_per_second': 0.0,
                'start_time': datetime.utcnow(),
                'last_reset': datetime.utcnow()
            }
            
            logger.info("📊 Query performance statistics reset")
    
    def export_metrics(self, filepath: str):
        """Export metrics to JSON file"""
        with self._lock:
            export_data = {
                'performance_summary': self.get_performance_summary(),
                'query_stats': self.get_query_stats(100),
                'slow_queries': self.get_slow_queries(100),
                'export_timestamp': datetime.utcnow().isoformat()
            }
            
            with open(filepath, 'w') as f:
                json.dump(export_data, f, indent=2, default=str)
            
            logger.info(f"📁 Query metrics exported to {filepath}")

# Global query monitor instance
query_monitor = QueryPerformanceMonitor()

def setup_sqlalchemy_monitoring(engine: Engine):
    """
    Set up SQLAlchemy event listeners for query monitoring
    Phase 6.1: Add query execution time tracking using SQLAlchemy events
    """
    
    @event.listens_for(engine, "before_cursor_execute")
    def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        """Record query start time"""
        context._query_start_time = time.time()
        context._query_statement = statement
    
    @event.listens_for(engine, "after_cursor_execute")
    def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        """Record query completion and metrics"""
        if hasattr(context, '_query_start_time'):
            execution_time = time.time() - context._query_start_time
            
            # Get connection info safely
            try:
                connection_id = str(id(conn.connection))  # Use object ID as connection identifier
            except:
                connection_id = 'unknown'
            
            # Get rows affected
            rows_affected = getattr(cursor, 'rowcount', None)
            if rows_affected == -1:  # Some drivers return -1 for SELECT
                rows_affected = None
            
            # Record the query
            query_monitor.record_query(
                query=statement,
                execution_time=execution_time,
                connection_id=str(connection_id)[:50],  # Truncate long connection strings
                rows_affected=rows_affected
            )
    
    @event.listens_for(engine, "handle_error")
    def handle_error(exception_context):
        """Record query errors"""
        if hasattr(exception_context, 'statement'):
            query_monitor.record_query(
                query=exception_context.statement or "Unknown",
                execution_time=0.0,
                error=str(exception_context.original_exception)[:200]
            )
    
    logger.info("🔧 SQLAlchemy query monitoring events configured")

def get_query_monitor() -> QueryPerformanceMonitor:
    """Get the global query monitor instance"""
    return query_monitor