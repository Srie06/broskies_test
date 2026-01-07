"""
Automated Database Maintenance Procedures for BroskiesHub V3
Implements scheduled VACUUM, ANALYZE, REINDEX, and cleanup operations
Phase 6.3: Database maintenance automation
"""

import logging
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)

class DatabaseMaintenanceManager:
    """Manages automated database maintenance operations"""
    
    def __init__(self, database_service):
        self.db_service = database_service
        self.engine = database_service.engine
        self.SessionLocal = database_service.SessionLocal
        self.maintenance_log = []
        
        logger.info("🔧 Database maintenance manager initialized")
    
    def run_vacuum_analyze(self, table_name: str = "user_profiles", full_vacuum: bool = False) -> Dict[str, Any]:
        """
        Run VACUUM ANALYZE on specified table
        VACUUM reclaims storage and updates statistics
        """
        start_time = time.time()
        operation = "VACUUM FULL ANALYZE" if full_vacuum else "VACUUM ANALYZE"
        
        try:
            with self.SessionLocal() as session:
                # Get table size before maintenance
                size_before = self._get_table_size(session, table_name)
                
                # Run VACUUM ANALYZE
                vacuum_cmd = f"{operation} {table_name}"
                logger.info(f"🧹 Starting {operation} on {table_name}...")
                
                session.execute(text(vacuum_cmd))
                session.commit()
                
                # Get table size after maintenance
                size_after = self._get_table_size(session, table_name)
                
                execution_time = time.time() - start_time
                space_reclaimed = size_before - size_after
                
                result = {
                    'operation': operation,
                    'table': table_name,
                    'execution_time_seconds': round(execution_time, 2),
                    'size_before_mb': round(size_before / (1024 * 1024), 2),
                    'size_after_mb': round(size_after / (1024 * 1024), 2),
                    'space_reclaimed_mb': round(space_reclaimed / (1024 * 1024), 2),
                    'success': True,
                    'timestamp': datetime.utcnow().isoformat()
                }
                
                self._log_maintenance_operation(result)
                logger.info(f"✅ {operation} completed on {table_name} in {execution_time:.2f}s, reclaimed {space_reclaimed/(1024*1024):.2f}MB")
                
                return result
                
        except SQLAlchemyError as e:
            error_result = {
                'operation': operation,
                'table': table_name,
                'execution_time_seconds': round(time.time() - start_time, 2),
                'error': str(e),
                'success': False,
                'timestamp': datetime.utcnow().isoformat()
            }
            
            self._log_maintenance_operation(error_result)
            logger.error(f"❌ {operation} failed on {table_name}: {str(e)}")
            
            return error_result
    
    def run_reindex(self, index_name: Optional[str] = None, table_name: str = "user_profiles") -> Dict[str, Any]:
        """
        Run REINDEX on specified index or all indexes for a table
        Rebuilds indexes to remove bloat and improve performance
        """
        start_time = time.time()
        
        try:
            with self.SessionLocal() as session:
                if index_name:
                    # Reindex specific index
                    reindex_cmd = f"REINDEX INDEX {index_name}"
                    operation = f"REINDEX INDEX {index_name}"
                else:
                    # Reindex all indexes for table
                    reindex_cmd = f"REINDEX TABLE {table_name}"
                    operation = f"REINDEX TABLE {table_name}"
                
                logger.info(f"🔄 Starting {operation}...")
                
                # Get index sizes before reindex
                index_stats_before = self._get_index_stats(session, table_name)
                
                session.execute(text(reindex_cmd))
                session.commit()
                
                # Get index sizes after reindex
                index_stats_after = self._get_index_stats(session, table_name)
                
                execution_time = time.time() - start_time
                
                result = {
                    'operation': operation,
                    'table': table_name,
                    'index_name': index_name,
                    'execution_time_seconds': round(execution_time, 2),
                    'indexes_before': index_stats_before,
                    'indexes_after': index_stats_after,
                    'success': True,
                    'timestamp': datetime.utcnow().isoformat()
                }
                
                self._log_maintenance_operation(result)
                logger.info(f"✅ {operation} completed in {execution_time:.2f}s")
                
                return result
                
        except SQLAlchemyError as e:
            error_result = {
                'operation': operation,
                'table': table_name,
                'index_name': index_name,
                'execution_time_seconds': round(time.time() - start_time, 2),
                'error': str(e),
                'success': False,
                'timestamp': datetime.utcnow().isoformat()
            }
            
            self._log_maintenance_operation(error_result)
            logger.error(f"❌ {operation} failed: {str(e)}")
            
            return error_result
    
    def update_table_statistics(self, table_name: str = "user_profiles") -> Dict[str, Any]:
        """
        Update table statistics using ANALYZE
        Critical after bulk operations for query optimizer
        """
        start_time = time.time()
        
        try:
            with self.SessionLocal() as session:
                logger.info(f"📊 Updating statistics for {table_name}...")
                
                # Get statistics before update
                stats_before = self._get_table_statistics(session, table_name)
                
                session.execute(text(f"ANALYZE {table_name}"))
                session.commit()
                
                # Get statistics after update
                stats_after = self._get_table_statistics(session, table_name)
                
                execution_time = time.time() - start_time
                
                result = {
                    'operation': f'ANALYZE {table_name}',
                    'table': table_name,
                    'execution_time_seconds': round(execution_time, 2),
                    'stats_before': stats_before,
                    'stats_after': stats_after,
                    'success': True,
                    'timestamp': datetime.utcnow().isoformat()
                }
                
                self._log_maintenance_operation(result)
                logger.info(f"✅ Statistics updated for {table_name} in {execution_time:.2f}s")
                
                return result
                
        except SQLAlchemyError as e:
            error_result = {
                'operation': f'ANALYZE {table_name}',
                'table': table_name,
                'execution_time_seconds': round(time.time() - start_time, 2),
                'error': str(e),
                'success': False,
                'timestamp': datetime.utcnow().isoformat()
            }
            
            self._log_maintenance_operation(error_result)
            logger.error(f"❌ Statistics update failed for {table_name}: {str(e)}")
            
            return error_result
    
    def check_table_bloat(self, table_name: str = "user_profiles") -> Dict[str, Any]:
        """
        Check table bloat and recommend maintenance actions
        """
        try:
            with self.SessionLocal() as session:
                # Query to check table bloat
                bloat_query = text("""
                    SELECT 
                        schemaname,
                        tablename,
                        attname,
                        n_distinct,
                        correlation,
                        most_common_vals,
                        most_common_freqs,
                        histogram_bounds,
                        null_frac
                    FROM pg_stats 
                    WHERE tablename = :table_name
                """)
                
                stats_result = session.execute(bloat_query, {"table_name": table_name}).fetchall()
                
                # Get table size information
                size_query = text("""
                    SELECT 
                        pg_size_pretty(pg_total_relation_size(:table_name)) as total_size,
                        pg_size_pretty(pg_relation_size(:table_name)) as table_size,
                        pg_size_pretty(pg_total_relation_size(:table_name) - pg_relation_size(:table_name)) as index_size,
                        pg_stat_get_live_tuples(c.oid) as live_tuples,
                        pg_stat_get_dead_tuples(c.oid) as dead_tuples
                    FROM pg_class c
                    WHERE c.relname = :table_name
                """)
                
                size_result = session.execute(size_query, {"table_name": table_name}).fetchone()
                
                if size_result:
                    dead_tuple_ratio = 0
                    if size_result.live_tuples > 0:
                        dead_tuple_ratio = size_result.dead_tuples / (size_result.live_tuples + size_result.dead_tuples)
                    
                    # Determine maintenance recommendations
                    recommendations = []
                    if dead_tuple_ratio > 0.2:
                        recommendations.append("VACUUM recommended - high dead tuple ratio")
                    if dead_tuple_ratio > 0.5:
                        recommendations.append("VACUUM FULL recommended - very high dead tuple ratio")
                    
                    bloat_info = {
                        'table': table_name,
                        'total_size': size_result.total_size,
                        'table_size': size_result.table_size,
                        'index_size': size_result.index_size,
                        'live_tuples': size_result.live_tuples,
                        'dead_tuples': size_result.dead_tuples,
                        'dead_tuple_ratio': round(dead_tuple_ratio, 4),
                        'recommendations': recommendations,
                        'needs_maintenance': dead_tuple_ratio > 0.2,
                        'timestamp': datetime.utcnow().isoformat()
                    }
                    
                    logger.info(f"📋 Table bloat analysis for {table_name}: {dead_tuple_ratio:.2%} dead tuples")
                    
                    return bloat_info
                else:
                    return {'error': f'Table {table_name} not found'}
                    
        except SQLAlchemyError as e:
            logger.error(f"❌ Error checking table bloat: {str(e)}")
            return {'error': str(e)}
    
    def cleanup_old_audit_logs(self, retention_days: int = 90) -> Dict[str, Any]:
        """
        Clean up old audit logs based on retention policy
        """
        start_time = time.time()
        cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
        
        try:
            with self.SessionLocal() as session:
                # Check if audit_log table exists
                table_exists = session.execute(text("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_name = 'audit_log'
                    )
                """)).fetchone()[0]
                
                if not table_exists:
                    return {
                        'operation': 'cleanup_audit_logs',
                        'message': 'audit_log table does not exist',
                        'records_deleted': 0,
                        'success': True
                    }
                
                # Count records to be deleted
                count_query = text("""
                    SELECT COUNT(*) FROM audit_log 
                    WHERE created_at < :cutoff_date
                """)
                
                records_to_delete = session.execute(count_query, {"cutoff_date": cutoff_date}).fetchone()[0]
                
                if records_to_delete > 0:
                    # Delete old audit logs
                    delete_query = text("""
                        DELETE FROM audit_log 
                        WHERE created_at < :cutoff_date
                    """)
                    
                    session.execute(delete_query, {"cutoff_date": cutoff_date})
                    session.commit()
                    
                    logger.info(f"🗑️ Deleted {records_to_delete} old audit log records (older than {retention_days} days)")
                
                execution_time = time.time() - start_time
                
                result = {
                    'operation': 'cleanup_audit_logs',
                    'retention_days': retention_days,
                    'cutoff_date': cutoff_date.isoformat(),
                    'records_deleted': records_to_delete,
                    'execution_time_seconds': round(execution_time, 2),
                    'success': True,
                    'timestamp': datetime.utcnow().isoformat()
                }
                
                self._log_maintenance_operation(result)
                return result
                
        except SQLAlchemyError as e:
            error_result = {
                'operation': 'cleanup_audit_logs',
                'retention_days': retention_days,
                'execution_time_seconds': round(time.time() - start_time, 2),
                'error': str(e),
                'success': False,
                'timestamp': datetime.utcnow().isoformat()
            }
            
            self._log_maintenance_operation(error_result)
            logger.error(f"❌ Audit log cleanup failed: {str(e)}")
            
            return error_result
    
    def run_full_maintenance(self, include_reindex: bool = False) -> Dict[str, Any]:
        """
        Run complete maintenance routine
        Recommended for scheduled execution during low-traffic periods
        """
        start_time = time.time()
        maintenance_results = []
        
        logger.info("🔧 Starting full database maintenance routine...")
        
        # 1. Check table bloat first
        bloat_check = self.check_table_bloat()
        maintenance_results.append(bloat_check)
        
        # 2. Update statistics
        stats_result = self.update_table_statistics()
        maintenance_results.append(stats_result)
        
        # 3. Run VACUUM ANALYZE (or VACUUM FULL if high bloat)
        needs_full_vacuum = bloat_check.get('dead_tuple_ratio', 0) > 0.5
        vacuum_result = self.run_vacuum_analyze(full_vacuum=needs_full_vacuum)
        maintenance_results.append(vacuum_result)
        
        # 4. Reindex if requested or if high bloat detected
        if include_reindex or needs_full_vacuum:
            reindex_result = self.run_reindex()
            maintenance_results.append(reindex_result)
        
        # 5. Clean up old audit logs
        cleanup_result = self.cleanup_old_audit_logs()
        maintenance_results.append(cleanup_result)
        
        total_time = time.time() - start_time
        successful_operations = sum(1 for result in maintenance_results if result.get('success', False))
        
        summary = {
            'operation': 'full_maintenance',
            'total_execution_time_seconds': round(total_time, 2),
            'operations_completed': len(maintenance_results),
            'successful_operations': successful_operations,
            'failed_operations': len(maintenance_results) - successful_operations,
            'included_reindex': include_reindex,
            'results': maintenance_results,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        self._log_maintenance_operation(summary)
        logger.info(f"✅ Full maintenance completed in {total_time:.2f}s - {successful_operations}/{len(maintenance_results)} operations successful")
        
        return summary
    
    def get_maintenance_schedule_recommendations(self) -> Dict[str, Any]:
        """
        Analyze database usage and recommend maintenance schedule
        """
        try:
            with self.SessionLocal() as session:
                # Get database activity metrics
                activity_query = text("""
                    SELECT 
                        COUNT(*) as total_records,
                        COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '24 hours') as records_last_24h,
                        COUNT(*) FILTER (WHERE updated_at > NOW() - INTERVAL '24 hours') as updates_last_24h,
                        MAX(updated_at) as last_update
                    FROM user_profiles
                """)
                
                activity_result = session.execute(activity_query).fetchone()
                
                # Get table bloat info
                bloat_info = self.check_table_bloat()
                
                # Calculate recommendations based on activity
                daily_activity = activity_result.records_last_24h + activity_result.updates_last_24h
                
                recommendations = {
                    'database_size': 'small' if activity_result.total_records < 10000 else 'medium' if activity_result.total_records < 100000 else 'large',
                    'activity_level': 'low' if daily_activity < 100 else 'medium' if daily_activity < 1000 else 'high',
                    'current_bloat_level': bloat_info.get('dead_tuple_ratio', 0),
                    'maintenance_urgency': 'low',
                    'recommended_schedule': {}
                }
                
                # Determine maintenance urgency
                if bloat_info.get('dead_tuple_ratio', 0) > 0.5:
                    recommendations['maintenance_urgency'] = 'high'
                elif bloat_info.get('dead_tuple_ratio', 0) > 0.2:
                    recommendations['maintenance_urgency'] = 'medium'
                
                # Recommend schedule based on activity and size
                if recommendations['activity_level'] == 'high':
                    recommendations['recommended_schedule'] = {
                        'vacuum_analyze': 'daily',
                        'reindex': 'weekly',
                        'full_vacuum': 'monthly',
                        'statistics_update': 'after_bulk_operations'
                    }
                elif recommendations['activity_level'] == 'medium':
                    recommendations['recommended_schedule'] = {
                        'vacuum_analyze': 'every_3_days',
                        'reindex': 'bi_weekly',
                        'full_vacuum': 'quarterly',
                        'statistics_update': 'weekly'
                    }
                else:
                    recommendations['recommended_schedule'] = {
                        'vacuum_analyze': 'weekly',
                        'reindex': 'monthly',
                        'full_vacuum': 'semi_annually',
                        'statistics_update': 'bi_weekly'
                    }
                
                recommendations['next_recommended_maintenance'] = datetime.utcnow() + timedelta(days=1 if recommendations['maintenance_urgency'] == 'high' else 7)
                
                return recommendations
                
        except SQLAlchemyError as e:
            logger.error(f"❌ Error generating maintenance recommendations: {str(e)}")
            return {'error': str(e)}
    
    def get_maintenance_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent maintenance operation history"""
        return self.maintenance_log[-limit:] if self.maintenance_log else []
    
    def export_maintenance_report(self, filepath: str):
        """Export maintenance history and recommendations to file"""
        try:
            import json
            
            report = {
                'generated_at': datetime.utcnow().isoformat(),
                'maintenance_history': self.get_maintenance_history(),
                'current_bloat_status': self.check_table_bloat(),
                'schedule_recommendations': self.get_maintenance_schedule_recommendations()
            }
            
            with open(filepath, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            
            logger.info(f"📁 Maintenance report exported to {filepath}")
            
        except Exception as e:
            logger.error(f"❌ Failed to export maintenance report: {str(e)}")
    
    # Helper methods
    
    def _get_table_size(self, session, table_name: str) -> int:
        """Get table size in bytes"""
        try:
            result = session.execute(
                text(f"SELECT pg_total_relation_size('{table_name}')")
            ).fetchone()
            return result[0] if result else 0
        except:
            return 0
    
    def _get_index_stats(self, session, table_name: str) -> List[Dict[str, Any]]:
        """Get index statistics for a table"""
        try:
            query = text("""
                SELECT 
                    indexname,
                    pg_size_pretty(pg_relation_size(indexname::regclass)) as size
                FROM pg_indexes 
                WHERE tablename = :table_name
            """)
            
            results = session.execute(query, {"table_name": table_name}).fetchall()
            return [{'name': row.indexname, 'size': row.size} for row in results]
        except:
            return []
    
    def _get_table_statistics(self, session, table_name: str) -> Dict[str, Any]:
        """Get table statistics"""
        try:
            query = text("""
                SELECT 
                    n_tup_ins as inserts,
                    n_tup_upd as updates,
                    n_tup_del as deletes,
                    n_live_tup as live_tuples,
                    n_dead_tup as dead_tuples,
                    last_vacuum,
                    last_autovacuum,
                    last_analyze,
                    last_autoanalyze
                FROM pg_stat_user_tables 
                WHERE relname = :table_name
            """)
            
            result = session.execute(query, {"table_name": table_name}).fetchone()
            if result:
                return {
                    'inserts': result.inserts,
                    'updates': result.updates,
                    'deletes': result.deletes,
                    'live_tuples': result.live_tuples,
                    'dead_tuples': result.dead_tuples,
                    'last_vacuum': result.last_vacuum.isoformat() if result.last_vacuum else None,
                    'last_autovacuum': result.last_autovacuum.isoformat() if result.last_autovacuum else None,
                    'last_analyze': result.last_analyze.isoformat() if result.last_analyze else None,
                    'last_autoanalyze': result.last_autoanalyze.isoformat() if result.last_autoanalyze else None
                }
            return {}
        except:
            return {}
    
    def _log_maintenance_operation(self, operation_result: Dict[str, Any]):
        """Log maintenance operation to internal history"""
        self.maintenance_log.append(operation_result)
        
        # Keep only last 1000 operations in memory
        if len(self.maintenance_log) > 1000:
            self.maintenance_log = self.maintenance_log[-1000:]

# Global maintenance manager instance
maintenance_manager = None

def get_maintenance_manager(database_service) -> DatabaseMaintenanceManager:
    """Get or create the global maintenance manager instance"""
    global maintenance_manager
    if maintenance_manager is None:
        maintenance_manager = DatabaseMaintenanceManager(database_service)
    return maintenance_manager