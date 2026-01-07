"""
Production Monitoring and Alerting System for BroskiesHub V3
Phase 10.2: Comprehensive monitoring, alerting, and capacity planning
"""

import logging
import time
import threading
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import json
import statistics

logger = logging.getLogger(__name__)

class AlertSeverity(Enum):
    """Alert severity levels"""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"

class AlertStatus(Enum):
    """Alert status"""
    ACTIVE = "active"
    RESOLVED = "resolved"
    ACKNOWLEDGED = "acknowledged"

@dataclass
class Alert:
    """Alert data structure"""
    id: str
    name: str
    severity: AlertSeverity
    status: AlertStatus
    message: str
    metric_name: str
    current_value: float
    threshold_value: float
    timestamp: str
    resolved_timestamp: Optional[str] = None
    acknowledged_by: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        result = asdict(self)
        result['severity'] = self.severity.value
        result['status'] = self.status.value
        return result

@dataclass
class MetricThreshold:
    """Metric threshold configuration"""
    metric_name: str
    warning_threshold: float
    critical_threshold: float
    comparison: str  # 'gt', 'lt', 'eq'
    duration_seconds: int = 300  # 5 minutes
    description: str = ""

class ProductionMonitoringSystem:
    """Comprehensive production monitoring and alerting system"""
    
    def __init__(self, db_service, cache_service=None, maintenance_scheduler=None):
        self.db_service = db_service
        self.cache_service = cache_service
        self.maintenance_scheduler = maintenance_scheduler
        
        # Monitoring state
        self.active_alerts = {}
        self.alert_history = []
        self.metric_history = {}
        self.is_monitoring = False
        self.monitoring_thread = None
        
        # Alert handlers
        self.alert_handlers = []
        
        # Configure default thresholds
        self.thresholds = self._get_default_thresholds()
        
        logger.info("🔍 Production monitoring system initialized")
    
    def _get_default_thresholds(self) -> List[MetricThreshold]:
        """Get default monitoring thresholds"""
        return [
            # Database performance thresholds
            MetricThreshold(
                metric_name="avg_response_time_ms",
                warning_threshold=500.0,
                critical_threshold=1000.0,
                comparison="gt",
                description="Average database response time"
            ),
            MetricThreshold(
                metric_name="slow_query_percentage",
                warning_threshold=5.0,
                critical_threshold=10.0,
                comparison="gt",
                description="Percentage of slow queries"
            ),
            MetricThreshold(
                metric_name="queries_per_second",
                warning_threshold=50.0,
                critical_threshold=100.0,
                comparison="gt",
                description="Database query rate"
            ),
            
            # Connection pool thresholds
            MetricThreshold(
                metric_name="pool_utilization_percent",
                warning_threshold=75.0,
                critical_threshold=90.0,
                comparison="gt",
                description="Connection pool utilization"
            ),
            MetricThreshold(
                metric_name="pool_exhaustion_count",
                warning_threshold=1.0,
                critical_threshold=5.0,
                comparison="gt",
                description="Connection pool exhaustion events"
            ),
            
            # Cache performance thresholds
            MetricThreshold(
                metric_name="cache_hit_rate_percent",
                warning_threshold=50.0,
                critical_threshold=30.0,
                comparison="lt",
                description="Cache hit rate"
            ),
            
            # System resource thresholds
            MetricThreshold(
                metric_name="database_size_gb",
                warning_threshold=80.0,
                critical_threshold=90.0,
                comparison="gt",
                description="Database size"
            ),
            MetricThreshold(
                metric_name="table_bloat_percentage",
                warning_threshold=20.0,
                critical_threshold=50.0,
                comparison="gt",
                description="Table bloat percentage"
            )
        ]
    
    def add_alert_handler(self, handler: Callable[[Alert], None]):
        """Add an alert handler function"""
        self.alert_handlers.append(handler)
        logger.info(f"Added alert handler: {handler.__name__}")
    
    def collect_metrics(self) -> Dict[str, float]:
        """Collect all monitoring metrics"""
        metrics = {}
        
        try:
            # Database performance metrics
            perf_metrics = self.db_service.get_performance_metrics()
            real_time = self.db_service.get_real_time_metrics()
            
            metrics.update({
                'avg_response_time_ms': perf_metrics.get('avg_response_time', 0),
                'queries_per_second': real_time.get('queries_per_second', 0),
                'total_queries': perf_metrics.get('total_queries', 0),
                'slow_queries': perf_metrics.get('slow_queries', 0)
            })
            
            # Calculate slow query percentage
            if metrics['total_queries'] > 0:
                metrics['slow_query_percentage'] = (metrics['slow_queries'] / metrics['total_queries']) * 100
            else:
                metrics['slow_query_percentage'] = 0
            
        except Exception as e:
            logger.error(f"Failed to collect performance metrics: {str(e)}")
        
        try:
            # Connection pool metrics
            pool_status = self.db_service.get_connection_pool_status()
            pool_stats = self.db_service.get_connection_pool_statistics()
            
            pool_size = pool_status.get('pool_size', 1)
            checked_out = pool_status.get('checked_out', 0)
            
            metrics.update({
                'pool_utilization_percent': (checked_out / pool_size) * 100,
                'pool_exhaustion_count': pool_stats.get('pool_exhaustion_count', 0),
                'total_connections_created': pool_stats.get('total_connections_created', 0)
            })
            
        except Exception as e:
            logger.error(f"Failed to collect pool metrics: {str(e)}")
        
        try:
            # Cache metrics
            if self.cache_service:
                cache_stats = self.cache_service.get_stats()
                metrics.update({
                    'cache_hit_rate_percent': cache_stats.get('hit_rate_percent', 0),
                    'cache_total_requests': cache_stats.get('total_requests', 0)
                })
            else:
                metrics.update({
                    'cache_hit_rate_percent': 0,
                    'cache_total_requests': 0
                })
                
        except Exception as e:
            logger.error(f"Failed to collect cache metrics: {str(e)}")
        
        try:
            # Database statistics
            db_stats = self.db_service.get_database_stats()
            metrics.update({
                'total_users': db_stats.get('total_users', 0),
                'completed_scans': db_stats.get('completed_scans', 0),
                'public_profiles': db_stats.get('public_profiles', 0)
            })
            
        except Exception as e:
            logger.error(f"Failed to collect database stats: {str(e)}")
        
        try:
            # Maintenance metrics
            if self.maintenance_scheduler:
                from database.maintenance.database_maintenance import get_maintenance_manager
                maintenance_manager = get_maintenance_manager(self.db_service)
                
                bloat_info = maintenance_manager.check_table_bloat()
                metrics.update({
                    'table_bloat_percentage': bloat_info.get('dead_tuple_ratio', 0) * 100
                })
            else:
                metrics['table_bloat_percentage'] = 0
                
        except Exception as e:
            logger.error(f"Failed to collect maintenance metrics: {str(e)}")
        
        # Add timestamp
        metrics['collection_timestamp'] = time.time()
        
        return metrics
    
    def store_metrics(self, metrics: Dict[str, float]):
        """Store metrics in history for trend analysis"""
        timestamp = metrics.get('collection_timestamp', time.time())
        
        for metric_name, value in metrics.items():
            if metric_name == 'collection_timestamp':
                continue
                
            if metric_name not in self.metric_history:
                self.metric_history[metric_name] = []
            
            self.metric_history[metric_name].append({
                'timestamp': timestamp,
                'value': value
            })
            
            # Keep only last 24 hours of data (assuming 1-minute intervals)
            cutoff_time = timestamp - (24 * 60 * 60)
            self.metric_history[metric_name] = [
                entry for entry in self.metric_history[metric_name]
                if entry['timestamp'] > cutoff_time
            ]
    
    def check_thresholds(self, metrics: Dict[str, float]) -> List[Alert]:
        """Check metrics against thresholds and generate alerts"""
        new_alerts = []
        current_time = datetime.utcnow()
        
        for threshold in self.thresholds:
            metric_value = metrics.get(threshold.metric_name)
            if metric_value is None:
                continue
            
            # Check if threshold is breached
            threshold_breached = False
            severity = None
            
            if threshold.comparison == 'gt':
                if metric_value > threshold.critical_threshold:
                    threshold_breached = True
                    severity = AlertSeverity.CRITICAL
                elif metric_value > threshold.warning_threshold:
                    threshold_breached = True
                    severity = AlertSeverity.WARNING
            elif threshold.comparison == 'lt':
                if metric_value < threshold.critical_threshold:
                    threshold_breached = True
                    severity = AlertSeverity.CRITICAL
                elif metric_value < threshold.warning_threshold:
                    threshold_breached = True
                    severity = AlertSeverity.WARNING
            
            alert_id = f"{threshold.metric_name}_{severity.value if severity else 'none'}"
            
            if threshold_breached and severity:
                # Check if alert already exists
                if alert_id not in self.active_alerts:
                    # Create new alert
                    alert = Alert(
                        id=alert_id,
                        name=f"{threshold.description} {severity.value.upper()}",
                        severity=severity,
                        status=AlertStatus.ACTIVE,
                        message=f"{threshold.description} is {metric_value:.2f} (threshold: {threshold.critical_threshold if severity == AlertSeverity.CRITICAL else threshold.warning_threshold})",
                        metric_name=threshold.metric_name,
                        current_value=metric_value,
                        threshold_value=threshold.critical_threshold if severity == AlertSeverity.CRITICAL else threshold.warning_threshold,
                        timestamp=current_time.isoformat(),
                        details={
                            'comparison': threshold.comparison,
                            'duration_seconds': threshold.duration_seconds
                        }
                    )
                    
                    self.active_alerts[alert_id] = alert
                    new_alerts.append(alert)
                    
                    logger.warning(f"🚨 New {severity.value} alert: {alert.message}")
                else:
                    # Update existing alert
                    existing_alert = self.active_alerts[alert_id]
                    existing_alert.current_value = metric_value
                    existing_alert.message = f"{threshold.description} is {metric_value:.2f} (threshold: {threshold.critical_threshold if severity == AlertSeverity.CRITICAL else threshold.warning_threshold})"
            else:
                # Check if we need to resolve an existing alert
                if alert_id in self.active_alerts:
                    alert = self.active_alerts[alert_id]
                    alert.status = AlertStatus.RESOLVED
                    alert.resolved_timestamp = current_time.isoformat()
                    
                    # Move to history
                    self.alert_history.append(alert)
                    del self.active_alerts[alert_id]
                    
                    logger.info(f"✅ Alert resolved: {alert.name}")
        
        return new_alerts
    
    def send_alerts(self, alerts: List[Alert]):
        """Send alerts to configured handlers"""
        for alert in alerts:
            for handler in self.alert_handlers:
                try:
                    handler(alert)
                except Exception as e:
                    logger.error(f"Alert handler failed: {str(e)}")
    
    def start_monitoring(self, interval_seconds: int = 60):
        """Start continuous monitoring"""
        if self.is_monitoring:
            logger.warning("Monitoring is already running")
            return
        
        self.is_monitoring = True
        self.monitoring_thread = threading.Thread(
            target=self._monitoring_loop,
            args=(interval_seconds,),
            daemon=True
        )
        self.monitoring_thread.start()
        
        logger.info(f"🔍 Started monitoring with {interval_seconds}s interval")
    
    def stop_monitoring(self):
        """Stop continuous monitoring"""
        self.is_monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)
        
        logger.info("🛑 Monitoring stopped")
    
    def _monitoring_loop(self, interval_seconds: int):
        """Main monitoring loop"""
        while self.is_monitoring:
            try:
                # Collect metrics
                metrics = self.collect_metrics()
                
                # Store metrics for trend analysis
                self.store_metrics(metrics)
                
                # Check thresholds and generate alerts
                new_alerts = self.check_thresholds(metrics)
                
                # Send new alerts
                if new_alerts:
                    self.send_alerts(new_alerts)
                
                # Log monitoring status
                if len(self.active_alerts) > 0:
                    logger.info(f"📊 Monitoring: {len(self.active_alerts)} active alerts")
                
            except Exception as e:
                logger.error(f"Monitoring loop error: {str(e)}")
            
            # Wait for next interval
            time.sleep(interval_seconds)
    
    def get_monitoring_status(self) -> Dict[str, Any]:
        """Get current monitoring status"""
        return {
            'is_monitoring': self.is_monitoring,
            'active_alerts_count': len(self.active_alerts),
            'total_thresholds': len(self.thresholds),
            'alert_handlers_count': len(self.alert_handlers),
            'metrics_tracked': len(self.metric_history),
            'last_collection': max(
                [max([entry['timestamp'] for entry in history]) for history in self.metric_history.values()]
            ) if self.metric_history else None
        }
    
    def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get all active alerts"""
        return [alert.to_dict() for alert in self.active_alerts.values()]
    
    def get_alert_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get alert history"""
        return [alert.to_dict() for alert in self.alert_history[-limit:]]
    
    def acknowledge_alert(self, alert_id: str, acknowledged_by: str) -> bool:
        """Acknowledge an active alert"""
        if alert_id in self.active_alerts:
            alert = self.active_alerts[alert_id]
            alert.status = AlertStatus.ACKNOWLEDGED
            alert.acknowledged_by = acknowledged_by
            
            logger.info(f"✅ Alert acknowledged by {acknowledged_by}: {alert.name}")
            return True
        
        return False
    
    def get_metric_trends(self, metric_name: str, hours: int = 24) -> Dict[str, Any]:
        """Get metric trends for capacity planning"""
        if metric_name not in self.metric_history:
            return {'error': f'No data for metric: {metric_name}'}
        
        cutoff_time = time.time() - (hours * 60 * 60)
        recent_data = [
            entry for entry in self.metric_history[metric_name]
            if entry['timestamp'] > cutoff_time
        ]
        
        if not recent_data:
            return {'error': f'No recent data for metric: {metric_name}'}
        
        values = [entry['value'] for entry in recent_data]
        timestamps = [entry['timestamp'] for entry in recent_data]
        
        # Calculate trend statistics
        trend_analysis = {
            'metric_name': metric_name,
            'time_range_hours': hours,
            'data_points': len(values),
            'current_value': values[-1] if values else 0,
            'min_value': min(values),
            'max_value': max(values),
            'avg_value': statistics.mean(values),
            'median_value': statistics.median(values),
            'std_deviation': statistics.stdev(values) if len(values) > 1 else 0,
            'first_timestamp': min(timestamps),
            'last_timestamp': max(timestamps)
        }
        
        # Calculate trend direction
        if len(values) >= 2:
            # Simple linear trend
            first_half = values[:len(values)//2]
            second_half = values[len(values)//2:]
            
            first_avg = statistics.mean(first_half)
            second_avg = statistics.mean(second_half)
            
            if second_avg > first_avg * 1.1:
                trend_analysis['trend'] = 'increasing'
            elif second_avg < first_avg * 0.9:
                trend_analysis['trend'] = 'decreasing'
            else:
                trend_analysis['trend'] = 'stable'
            
            trend_analysis['trend_percentage'] = ((second_avg - first_avg) / first_avg) * 100
        else:
            trend_analysis['trend'] = 'insufficient_data'
            trend_analysis['trend_percentage'] = 0
        
        return trend_analysis
    
    def generate_capacity_report(self) -> Dict[str, Any]:
        """Generate capacity planning report"""
        report = {
            'generated_at': datetime.utcnow().isoformat(),
            'monitoring_period_hours': 24,
            'metrics_analysis': {},
            'recommendations': [],
            'alerts_summary': {
                'active_alerts': len(self.active_alerts),
                'critical_alerts': len([a for a in self.active_alerts.values() if a.severity == AlertSeverity.CRITICAL]),
                'warning_alerts': len([a for a in self.active_alerts.values() if a.severity == AlertSeverity.WARNING])
            }
        }
        
        # Analyze key metrics
        key_metrics = [
            'avg_response_time_ms',
            'queries_per_second',
            'pool_utilization_percent',
            'cache_hit_rate_percent',
            'total_users',
            'table_bloat_percentage'
        ]
        
        for metric in key_metrics:
            trend = self.get_metric_trends(metric, 24)
            if 'error' not in trend:
                report['metrics_analysis'][metric] = trend
        
        # Generate recommendations
        recommendations = []
        
        # Database performance recommendations
        if 'avg_response_time_ms' in report['metrics_analysis']:
            avg_response = report['metrics_analysis']['avg_response_time_ms']
            if avg_response['current_value'] > 200:
                recommendations.append({
                    'category': 'performance',
                    'priority': 'high',
                    'recommendation': 'Consider query optimization or database scaling',
                    'metric': 'avg_response_time_ms',
                    'current_value': avg_response['current_value']
                })
        
        # Connection pool recommendations
        if 'pool_utilization_percent' in report['metrics_analysis']:
            pool_util = report['metrics_analysis']['pool_utilization_percent']
            if pool_util['current_value'] > 60:
                recommendations.append({
                    'category': 'capacity',
                    'priority': 'medium',
                    'recommendation': 'Consider increasing connection pool size',
                    'metric': 'pool_utilization_percent',
                    'current_value': pool_util['current_value']
                })
        
        # Cache performance recommendations
        if 'cache_hit_rate_percent' in report['metrics_analysis']:
            cache_hit = report['metrics_analysis']['cache_hit_rate_percent']
            if cache_hit['current_value'] < 70:
                recommendations.append({
                    'category': 'caching',
                    'priority': 'medium',
                    'recommendation': 'Review cache TTL settings and warming strategies',
                    'metric': 'cache_hit_rate_percent',
                    'current_value': cache_hit['current_value']
                })
        
        # Growth recommendations
        if 'total_users' in report['metrics_analysis']:
            users_trend = report['metrics_analysis']['total_users']
            if users_trend.get('trend') == 'increasing' and users_trend.get('trend_percentage', 0) > 20:
                recommendations.append({
                    'category': 'scaling',
                    'priority': 'high',
                    'recommendation': 'Plan for database scaling due to rapid user growth',
                    'metric': 'total_users',
                    'growth_rate': users_trend.get('trend_percentage', 0)
                })
        
        report['recommendations'] = recommendations
        
        return report

# Default alert handlers

def console_alert_handler(alert: Alert):
    """Simple console alert handler"""
    severity_emoji = {
        AlertSeverity.INFO: "ℹ️",
        AlertSeverity.WARNING: "⚠️",
        AlertSeverity.CRITICAL: "🚨"
    }
    
    emoji = severity_emoji.get(alert.severity, "📢")
    print(f"{emoji} [{alert.severity.value.upper()}] {alert.name}: {alert.message}")

def log_alert_handler(alert: Alert):
    """Log-based alert handler"""
    if alert.severity == AlertSeverity.CRITICAL:
        logger.critical(f"ALERT: {alert.name} - {alert.message}")
    elif alert.severity == AlertSeverity.WARNING:
        logger.warning(f"ALERT: {alert.name} - {alert.message}")
    else:
        logger.info(f"ALERT: {alert.name} - {alert.message}")

# Global monitoring instance
_monitoring_system = None

def get_monitoring_system(db_service, cache_service=None, maintenance_scheduler=None) -> ProductionMonitoringSystem:
    """Get or create the global monitoring system instance"""
    global _monitoring_system
    if _monitoring_system is None:
        _monitoring_system = ProductionMonitoringSystem(db_service, cache_service, maintenance_scheduler)
        
        # Add default alert handlers
        _monitoring_system.add_alert_handler(console_alert_handler)
        _monitoring_system.add_alert_handler(log_alert_handler)
    
    return _monitoring_system

def create_monitoring_endpoints():
    """Create FastAPI monitoring endpoints"""
    from fastapi import APIRouter
    
    monitoring_router = APIRouter(prefix="/monitoring", tags=["Production Monitoring"])
    
    @monitoring_router.get("/status")
    async def monitoring_status():
        """Get monitoring system status"""
        monitor = _monitoring_system
        if not monitor:
            return {"error": "Monitoring system not initialized"}
        
        return monitor.get_monitoring_status()
    
    @monitoring_router.get("/alerts")
    async def get_alerts():
        """Get active alerts"""
        monitor = _monitoring_system
        if not monitor:
            return {"error": "Monitoring system not initialized"}
        
        return {
            "active_alerts": monitor.get_active_alerts(),
            "alert_count": len(monitor.active_alerts)
        }
    
    @monitoring_router.get("/alerts/history")
    async def get_alert_history(limit: int = 100):
        """Get alert history"""
        monitor = _monitoring_system
        if not monitor:
            return {"error": "Monitoring system not initialized"}
        
        return {
            "alert_history": monitor.get_alert_history(limit),
            "total_count": len(monitor.alert_history)
        }
    
    @monitoring_router.post("/alerts/{alert_id}/acknowledge")
    async def acknowledge_alert(alert_id: str, acknowledged_by: str = "system"):
        """Acknowledge an alert"""
        monitor = _monitoring_system
        if not monitor:
            return {"error": "Monitoring system not initialized"}
        
        success = monitor.acknowledge_alert(alert_id, acknowledged_by)
        return {
            "success": success,
            "message": f"Alert {'acknowledged' if success else 'not found'}"
        }
    
    @monitoring_router.get("/metrics/{metric_name}/trend")
    async def get_metric_trend(metric_name: str, hours: int = 24):
        """Get metric trend analysis"""
        monitor = _monitoring_system
        if not monitor:
            return {"error": "Monitoring system not initialized"}
        
        return monitor.get_metric_trends(metric_name, hours)
    
    @monitoring_router.get("/capacity/report")
    async def get_capacity_report():
        """Get capacity planning report"""
        monitor = _monitoring_system
        if not monitor:
            return {"error": "Monitoring system not initialized"}
        
        return monitor.generate_capacity_report()
    
    @monitoring_router.post("/start")
    async def start_monitoring(interval_seconds: int = 60):
        """Start monitoring system"""
        monitor = _monitoring_system
        if not monitor:
            return {"error": "Monitoring system not initialized"}
        
        monitor.start_monitoring(interval_seconds)
        return {"message": f"Monitoring started with {interval_seconds}s interval"}
    
    @monitoring_router.post("/stop")
    async def stop_monitoring():
        """Stop monitoring system"""
        monitor = _monitoring_system
        if not monitor:
            return {"error": "Monitoring system not initialized"}
        
        monitor.stop_monitoring()
        return {"message": "Monitoring stopped"}
    
    return monitoring_router