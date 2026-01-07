"""
Performance Dashboard Data Provider for BroskiesHub V3
Phase 6.1: Create performance dashboard data endpoints
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dataclasses import asdict
from sqlalchemy import text
from database.monitoring.query_monitor import get_query_monitor
from database.monitoring.query_analyzer import get_query_analyzer

logger = logging.getLogger(__name__)

class PerformanceDashboard:
    """
    Provides comprehensive performance data for monitoring dashboards
    Phase 6.1: Performance dashboard data endpoints
    """
    
    def __init__(self, db_service):
        self.db_service = db_service
        self.query_monitor = get_query_monitor()
        self.query_analyzer = get_query_analyzer(db_service.SessionLocal)
        
        logger.info("📊 Performance Dashboard initialized")
    
    def get_dashboard_overview(self) -> Dict[str, Any]:
        """Get comprehensive performance overview for dashboard"""
        try:
            # Get query performance summary
            query_summary = self.query_monitor.get_performance_summary()
            
            # Get database statistics
            db_stats = self.db_service.get_database_stats()
            
            # Get connection pool stats
            pool_stats = self._get_connection_pool_stats()
            
            # Get system health indicators
            health_indicators = self._get_health_indicators()
            
            return {
                'timestamp': datetime.utcnow().isoformat(),
                'query_performance': query_summary,
                'database_stats': db_stats,
                'connection_pool': pool_stats,
                'health_indicators': health_indicators,
                'alerts': self._get_performance_alerts()
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to get dashboard overview: {str(e)}")
            return {
                'timestamp': datetime.utcnow().isoformat(),
                'error': str(e),
                'query_performance': {},
                'database_stats': {},
                'connection_pool': {},
                'health_indicators': {},
                'alerts': []
            }
    
    def get_query_performance_metrics(self) -> Dict[str, Any]:
        """Get detailed query performance metrics"""
        try:
            return {
                'summary': self.query_monitor.get_performance_summary(),
                'slow_queries': self.query_monitor.get_slow_queries(20),
                'query_stats': self.query_monitor.get_query_stats(15),
                'query_patterns': self._get_query_pattern_analysis()
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to get query performance metrics: {str(e)}")
            return {'error': str(e)}
    
    def get_database_health_metrics(self) -> Dict[str, Any]:
        """Get database health and system metrics"""
        try:
            with self.db_service.SessionLocal() as session:
                # Database size and growth
                db_size_query = text("""
                    SELECT 
                        pg_size_pretty(pg_database_size(current_database())) as database_size,
                        pg_database_size(current_database()) as database_size_bytes
                """)
                db_size_result = session.execute(db_size_query).fetchone()
                
                # Table sizes
                table_sizes_query = text("""
                    SELECT 
                        schemaname,
                        tablename,
                        pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size,
                        pg_total_relation_size(schemaname||'.'||tablename) as size_bytes
                    FROM pg_tables 
                    WHERE schemaname = 'public'
                    ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
                    LIMIT 10
                """)
                table_sizes = session.execute(table_sizes_query).fetchall()
                
                # Index usage statistics
                index_usage_query = text("""
                    SELECT 
                        schemaname,
                        tablename,
                        indexname,
                        idx_scan,
                        idx_tup_read,
                        idx_tup_fetch
                    FROM pg_stat_user_indexes 
                    ORDER BY idx_scan DESC
                    LIMIT 15
                """)
                index_usage = session.execute(index_usage_query).fetchall()
                
                # Connection statistics
                connection_stats_query = text("""
                    SELECT 
                        state,
                        COUNT(*) as count
                    FROM pg_stat_activity 
                    WHERE datname = current_database()
                    GROUP BY state
                """)
                connection_stats = session.execute(connection_stats_query).fetchall()
                
                return {
                    'database_size': {
                        'formatted': db_size_result.database_size,
                        'bytes': db_size_result.database_size_bytes
                    },
                    'table_sizes': [
                        {
                            'schema': row.schemaname,
                            'table': row.tablename,
                            'size_formatted': row.size,
                            'size_bytes': row.size_bytes
                        }
                        for row in table_sizes
                    ],
                    'index_usage': [
                        {
                            'schema': row.schemaname,
                            'table': row.tablename,
                            'index': row.indexname,
                            'scans': row.idx_scan,
                            'tuples_read': row.idx_tup_read,
                            'tuples_fetched': row.idx_tup_fetch
                        }
                        for row in index_usage
                    ],
                    'connections': [
                        {
                            'state': row.state or 'unknown',
                            'count': row.count
                        }
                        for row in connection_stats
                    ]
                }
                
        except Exception as e:
            logger.error(f"❌ Failed to get database health metrics: {str(e)}")
            return {'error': str(e)}
    
    def get_optimization_recommendations(self) -> Dict[str, Any]:
        """Get query optimization recommendations"""
        try:
            # Get slow queries for analysis
            slow_queries = self.query_monitor.get_slow_queries(10)
            
            # Analyze slow queries
            analyzed_queries = self.query_analyzer.analyze_slow_queries(slow_queries)
            
            # Get index recommendations
            index_recommendations = self.query_analyzer.get_index_recommendations()
            
            # Generate summary recommendations
            summary_recommendations = self._generate_summary_recommendations(
                analyzed_queries, index_recommendations
            )
            
            return {
                'analyzed_queries': analyzed_queries,
                'index_recommendations': index_recommendations,
                'summary_recommendations': summary_recommendations,
                'optimization_score': self._calculate_optimization_score(analyzed_queries)
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to get optimization recommendations: {str(e)}")
            return {'error': str(e)}
    
    def get_real_time_metrics(self) -> Dict[str, Any]:
        """Get real-time performance metrics for live monitoring"""
        try:
            # Get current performance summary
            current_metrics = self.query_monitor.get_performance_summary()
            
            # Get recent query activity (last 5 minutes)
            recent_queries = []
            cutoff_time = datetime.utcnow() - timedelta(minutes=5)
            
            for metrics in self.query_monitor.query_metrics:
                if metrics.timestamp > cutoff_time:
                    recent_queries.append({
                        'timestamp': metrics.timestamp.isoformat(),
                        'execution_time': metrics.execution_time,
                        'query_hash': metrics.query_hash,
                        'error': metrics.error
                    })
            
            # Calculate real-time statistics
            if recent_queries:
                recent_times = [q['execution_time'] for q in recent_queries]
                current_avg = sum(recent_times) / len(recent_times)
                current_max = max(recent_times)
                error_count = sum(1 for q in recent_queries if q['error'])
            else:
                current_avg = 0.0
                current_max = 0.0
                error_count = 0
            
            return {
                'timestamp': datetime.utcnow().isoformat(),
                'current_qps': len(recent_queries) / 5.0,  # Queries per second
                'current_avg_response_time': current_avg * 1000,  # Convert to ms
                'current_max_response_time': current_max * 1000,
                'recent_error_count': error_count,
                'total_queries': current_metrics['total_queries'],
                'slow_query_count': current_metrics['slow_queries'],
                'monitoring_enabled': current_metrics['monitoring_enabled']
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to get real-time metrics: {str(e)}")
            return {'error': str(e)}
    
    def _get_connection_pool_stats(self) -> Dict[str, Any]:
        """Get connection pool statistics"""
        try:
            pool = self.db_service.engine.pool
            
            return {
                'pool_size': pool.size(),
                'checked_in': pool.checkedin(),
                'checked_out': pool.checkedout(),
                'overflow': pool.overflow(),
                'invalid': pool.invalid(),
                'pool_status': 'healthy' if pool.checkedin() > 0 else 'warning'
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to get connection pool stats: {str(e)}")
            return {'error': str(e)}
    
    def _get_health_indicators(self) -> Dict[str, Any]:
        """Get system health indicators"""
        query_summary = self.query_monitor.get_performance_summary()
        
        # Calculate health scores (0-100)
        response_time_score = max(0, 100 - (query_summary['avg_response_time_ms'] / 10))
        slow_query_score = max(0, 100 - query_summary['slow_query_percentage'])
        
        overall_score = (response_time_score + slow_query_score) / 2
        
        # Determine health status
        if overall_score >= 80:
            status = 'excellent'
        elif overall_score >= 60:
            status = 'good'
        elif overall_score >= 40:
            status = 'warning'
        else:
            status = 'critical'
        
        return {
            'overall_score': round(overall_score, 1),
            'status': status,
            'response_time_score': round(response_time_score, 1),
            'slow_query_score': round(slow_query_score, 1),
            'uptime_hours': query_summary['uptime_seconds'] / 3600
        }
    
    def _get_performance_alerts(self) -> List[Dict[str, Any]]:
        """Get performance alerts and warnings"""
        alerts = []
        query_summary = self.query_monitor.get_performance_summary()
        
        # High average response time
        if query_summary['avg_response_time_ms'] > 200:
            alerts.append({
                'type': 'warning',
                'category': 'performance',
                'message': f"High average response time: {query_summary['avg_response_time_ms']:.1f}ms",
                'recommendation': 'Review slow queries and consider optimization'
            })
        
        # High slow query percentage
        if query_summary['slow_query_percentage'] > 10:
            alerts.append({
                'type': 'warning',
                'category': 'performance',
                'message': f"High slow query rate: {query_summary['slow_query_percentage']:.1f}%",
                'recommendation': 'Analyze and optimize slow queries'
            })
        
        # Low queries per second (might indicate issues)
        if query_summary['queries_per_second'] < 0.1 and query_summary['total_queries'] > 100:
            alerts.append({
                'type': 'info',
                'category': 'activity',
                'message': f"Low query activity: {query_summary['queries_per_second']:.2f} QPS",
                'recommendation': 'Monitor for potential connection issues'
            })
        
        return alerts
    
    def _get_query_pattern_analysis(self) -> Dict[str, Any]:
        """Analyze query patterns for insights"""
        query_stats = self.query_monitor.get_query_stats(50)
        
        if not query_stats:
            return {'total_patterns': 0}
        
        # Categorize queries by type
        categories = {
            'SELECT': 0,
            'INSERT': 0,
            'UPDATE': 0,
            'DELETE': 0,
            'OTHER': 0
        }
        
        total_time = 0
        for stat in query_stats:
            pattern = stat['query_pattern'].upper()
            total_time += stat['total_time']
            
            if pattern.startswith('SELECT'):
                categories['SELECT'] += stat['total_executions']
            elif pattern.startswith('INSERT'):
                categories['INSERT'] += stat['total_executions']
            elif pattern.startswith('UPDATE'):
                categories['UPDATE'] += stat['total_executions']
            elif pattern.startswith('DELETE'):
                categories['DELETE'] += stat['total_executions']
            else:
                categories['OTHER'] += stat['total_executions']
        
        return {
            'total_patterns': len(query_stats),
            'query_categories': categories,
            'total_execution_time': total_time,
            'most_frequent_queries': query_stats[:5]
        }
    
    def _generate_summary_recommendations(self, analyzed_queries: List, 
                                        index_recommendations: List) -> List[str]:
        """Generate high-level optimization recommendations"""
        recommendations = []
        
        # Analyze query issues
        critical_queries = [q for q in analyzed_queries 
                          if q.get('optimization_priority') == 'critical']
        high_priority_queries = [q for q in analyzed_queries 
                               if q.get('optimization_priority') == 'high']
        
        if critical_queries:
            recommendations.append(
                f"🚨 {len(critical_queries)} critical queries need immediate optimization"
            )
        
        if high_priority_queries:
            recommendations.append(
                f"⚠️ {len(high_priority_queries)} high-priority queries should be optimized"
            )
        
        # Analyze index recommendations
        high_priority_indexes = [r for r in index_recommendations 
                               if r.get('priority') == 'high']
        
        if high_priority_indexes:
            recommendations.append(
                f"📊 Consider adding {len(high_priority_indexes)} high-priority indexes"
            )
        
        # General recommendations
        query_summary = self.query_monitor.get_performance_summary()
        if query_summary['slow_query_percentage'] > 5:
            recommendations.append(
                "🐌 High slow query rate - review query optimization strategies"
            )
        
        if not recommendations:
            recommendations.append("✅ No critical performance issues detected")
        
        return recommendations
    
    def _calculate_optimization_score(self, analyzed_queries: List) -> int:
        """Calculate overall optimization score (0-100)"""
        if not analyzed_queries:
            return 100
        
        score = 100
        
        for query in analyzed_queries:
            priority = query.get('optimization_priority', 'low')
            if priority == 'critical':
                score -= 20
            elif priority == 'high':
                score -= 10
            elif priority == 'medium':
                score -= 5
            elif priority == 'low':
                score -= 2
        
        return max(0, score)

def get_performance_dashboard(db_service) -> PerformanceDashboard:
    """Get performance dashboard instance"""
    return PerformanceDashboard(db_service)