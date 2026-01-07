"""
Database Maintenance Scheduler for BroskiesHub V3
Implements automated scheduling for maintenance operations during low-traffic periods
Phase 6.3: Scheduled maintenance automation
"""

import logging
import asyncio
import schedule
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Callable
from threading import Thread
import json

from database.maintenance.database_maintenance import get_maintenance_manager

logger = logging.getLogger(__name__)

class MaintenanceScheduler:
    """Manages scheduled database maintenance operations"""
    
    def __init__(self, database_service, config: Optional[Dict[str, Any]] = None):
        self.db_service = database_service
        self.maintenance_manager = get_maintenance_manager(database_service)
        self.config = config or self._get_default_config()
        self.is_running = False
        self.scheduler_thread = None
        self.last_maintenance = {}
        
        logger.info("⏰ Maintenance scheduler initialized")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default maintenance schedule configuration"""
        return {
            'timezone': 'UTC',
            'low_traffic_hours': [2, 3, 4, 5],  # 2 AM - 5 AM
            'schedules': {
                'vacuum_analyze': {
                    'frequency': 'daily',
                    'time': '03:00',
                    'enabled': True
                },
                'update_statistics': {
                    'frequency': 'daily',
                    'time': '02:30',
                    'enabled': True
                },
                'reindex': {
                    'frequency': 'weekly',
                    'day': 'sunday',
                    'time': '04:00',
                    'enabled': True
                },
                'full_vacuum': {
                    'frequency': 'monthly',
                    'day': 1,  # First day of month
                    'time': '05:00',
                    'enabled': False  # Only run when high bloat detected
                },
                'cleanup_audit_logs': {
                    'frequency': 'weekly',
                    'day': 'saturday',
                    'time': '02:00',
                    'enabled': True,
                    'retention_days': 90
                },
                'bloat_check': {
                    'frequency': 'daily',
                    'time': '01:00',
                    'enabled': True
                },
                'full_maintenance': {
                    'frequency': 'weekly',
                    'day': 'sunday',
                    'time': '03:30',
                    'enabled': False  # Manual trigger only
                }
            },
            'notifications': {
                'enabled': True,
                'email_on_failure': True,
                'log_all_operations': True
            },
            'safety_checks': {
                'max_execution_time_minutes': 60,
                'skip_during_high_load': True,
                'require_low_traffic_period': True
            }
        }
    
    def start_scheduler(self):
        """Start the maintenance scheduler in a background thread"""
        if self.is_running:
            logger.warning("⚠️ Maintenance scheduler is already running")
            return
        
        self.is_running = True
        self._setup_schedules()
        
        # Start scheduler in background thread
        self.scheduler_thread = Thread(target=self._run_scheduler, daemon=True)
        self.scheduler_thread.start()
        
        logger.info("✅ Maintenance scheduler started")
    
    def stop_scheduler(self):
        """Stop the maintenance scheduler"""
        self.is_running = False
        schedule.clear()
        
        if self.scheduler_thread and self.scheduler_thread.is_alive():
            self.scheduler_thread.join(timeout=5)
        
        logger.info("🛑 Maintenance scheduler stopped")
    
    def _setup_schedules(self):
        """Set up all maintenance schedules"""
        schedules_config = self.config['schedules']
        
        # Daily vacuum analyze
        if schedules_config['vacuum_analyze']['enabled']:
            schedule.every().day.at(schedules_config['vacuum_analyze']['time']).do(
                self._safe_execute, 'vacuum_analyze', self._run_vacuum_analyze
            )
        
        # Daily statistics update
        if schedules_config['update_statistics']['enabled']:
            schedule.every().day.at(schedules_config['update_statistics']['time']).do(
                self._safe_execute, 'update_statistics', self._run_update_statistics
            )
        
        # Weekly reindex
        if schedules_config['reindex']['enabled']:
            day = schedules_config['reindex']['day']
            time_str = schedules_config['reindex']['time']
            getattr(schedule.every(), day).at(time_str).do(
                self._safe_execute, 'reindex', self._run_reindex
            )
        
        # Monthly full vacuum (conditional)
        if schedules_config['full_vacuum']['enabled']:
            # This will be handled by bloat check results
            pass
        
        # Weekly audit log cleanup
        if schedules_config['cleanup_audit_logs']['enabled']:
            day = schedules_config['cleanup_audit_logs']['day']
            time_str = schedules_config['cleanup_audit_logs']['time']
            getattr(schedule.every(), day).at(time_str).do(
                self._safe_execute, 'cleanup_audit_logs', self._run_cleanup_audit_logs
            )
        
        # Daily bloat check
        if schedules_config['bloat_check']['enabled']:
            schedule.every().day.at(schedules_config['bloat_check']['time']).do(
                self._safe_execute, 'bloat_check', self._run_bloat_check
            )
        
        logger.info(f"📅 Scheduled {len([s for s in schedules_config.values() if s.get('enabled')])} maintenance operations")
    
    def _run_scheduler(self):
        """Main scheduler loop"""
        logger.info("🔄 Maintenance scheduler loop started")
        
        while self.is_running:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            except Exception as e:
                logger.error(f"❌ Scheduler error: {str(e)}")
                time.sleep(60)
        
        logger.info("🔄 Maintenance scheduler loop stopped")
    
    def _safe_execute(self, operation_name: str, operation_func: Callable):
        """Safely execute maintenance operation with error handling and safety checks"""
        start_time = time.time()
        
        try:
            # Safety checks
            if not self._is_safe_to_run_maintenance():
                logger.info(f"⏸️ Skipping {operation_name} - safety checks failed")
                return
            
            logger.info(f"🔧 Starting scheduled {operation_name}")
            
            # Execute the operation
            result = operation_func()
            
            execution_time = time.time() - start_time
            
            # Log successful operation
            self.last_maintenance[operation_name] = {
                'timestamp': datetime.utcnow().isoformat(),
                'execution_time_seconds': round(execution_time, 2),
                'success': result.get('success', True),
                'result': result
            }
            
            if result.get('success', True):
                logger.info(f"✅ Scheduled {operation_name} completed successfully in {execution_time:.2f}s")
            else:
                logger.error(f"❌ Scheduled {operation_name} failed: {result.get('error', 'Unknown error')}")
                self._handle_maintenance_failure(operation_name, result)
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = str(e)
            
            # Log failed operation
            self.last_maintenance[operation_name] = {
                'timestamp': datetime.utcnow().isoformat(),
                'execution_time_seconds': round(execution_time, 2),
                'success': False,
                'error': error_msg
            }
            
            logger.error(f"❌ Scheduled {operation_name} failed with exception: {error_msg}")
            self._handle_maintenance_failure(operation_name, {'error': error_msg})
    
    def _is_safe_to_run_maintenance(self) -> bool:
        """Check if it's safe to run maintenance operations"""
        safety_config = self.config['safety_checks']
        
        # Check if we're in low traffic period
        if safety_config.get('require_low_traffic_period', True):
            current_hour = datetime.now().hour
            low_traffic_hours = self.config.get('low_traffic_hours', [2, 3, 4, 5])
            
            if current_hour not in low_traffic_hours:
                logger.debug(f"Not in low traffic period (current hour: {current_hour})")
                return False
        
        # Check database load (if monitoring is available)
        if safety_config.get('skip_during_high_load', True):
            try:
                # Get current performance metrics
                if hasattr(self.db_service, 'get_real_time_metrics'):
                    metrics = self.db_service.get_real_time_metrics()
                    
                    # Skip if high query rate or slow queries
                    if metrics.get('queries_per_second', 0) > 50:
                        logger.debug("High query rate detected, skipping maintenance")
                        return False
                    
                    if metrics.get('avg_query_time_ms', 0) > 500:
                        logger.debug("High average query time detected, skipping maintenance")
                        return False
            except Exception as e:
                logger.debug(f"Could not check database load: {str(e)}")
        
        return True
    
    def _handle_maintenance_failure(self, operation_name: str, result: Dict[str, Any]):
        """Handle maintenance operation failures"""
        if self.config['notifications']['email_on_failure']:
            # TODO: Implement email notifications
            logger.warning(f"📧 Email notification would be sent for failed {operation_name}")
        
        # Log detailed failure information
        logger.error(f"🚨 Maintenance failure details for {operation_name}: {json.dumps(result, indent=2)}")
    
    # Individual maintenance operation methods
    
    def _run_vacuum_analyze(self) -> Dict[str, Any]:
        """Run scheduled VACUUM ANALYZE"""
        return self.maintenance_manager.run_vacuum_analyze()
    
    def _run_update_statistics(self) -> Dict[str, Any]:
        """Run scheduled statistics update"""
        return self.maintenance_manager.update_table_statistics()
    
    def _run_reindex(self) -> Dict[str, Any]:
        """Run scheduled REINDEX"""
        return self.maintenance_manager.run_reindex()
    
    def _run_cleanup_audit_logs(self) -> Dict[str, Any]:
        """Run scheduled audit log cleanup"""
        retention_days = self.config['schedules']['cleanup_audit_logs'].get('retention_days', 90)
        return self.maintenance_manager.cleanup_old_audit_logs(retention_days)
    
    def _run_bloat_check(self) -> Dict[str, Any]:
        """Run scheduled bloat check and trigger maintenance if needed"""
        bloat_result = self.maintenance_manager.check_table_bloat()
        
        # If high bloat detected, trigger full vacuum
        if bloat_result.get('dead_tuple_ratio', 0) > 0.5:
            logger.warning(f"🚨 High table bloat detected ({bloat_result['dead_tuple_ratio']:.2%}), triggering full vacuum")
            
            # Run full vacuum immediately
            full_vacuum_result = self.maintenance_manager.run_vacuum_analyze(full_vacuum=True)
            
            return {
                'operation': 'bloat_check_with_full_vacuum',
                'bloat_check': bloat_result,
                'full_vacuum': full_vacuum_result,
                'success': full_vacuum_result.get('success', False)
            }
        
        return bloat_result
    
    # Manual trigger methods
    
    def trigger_maintenance_now(self, operation: str) -> Dict[str, Any]:
        """Manually trigger a maintenance operation"""
        if not self._is_safe_to_run_maintenance():
            return {
                'success': False,
                'error': 'Safety checks failed - not safe to run maintenance now'
            }
        
        operation_map = {
            'vacuum_analyze': self._run_vacuum_analyze,
            'update_statistics': self._run_update_statistics,
            'reindex': self._run_reindex,
            'cleanup_audit_logs': self._run_cleanup_audit_logs,
            'bloat_check': self._run_bloat_check,
            'full_maintenance': lambda: self.maintenance_manager.run_full_maintenance(include_reindex=True)
        }
        
        if operation not in operation_map:
            return {
                'success': False,
                'error': f'Unknown operation: {operation}'
            }
        
        try:
            logger.info(f"🔧 Manually triggering {operation}")
            result = operation_map[operation]()
            
            # Update last maintenance record
            self.last_maintenance[f"manual_{operation}"] = {
                'timestamp': datetime.utcnow().isoformat(),
                'success': result.get('success', True),
                'result': result,
                'triggered_manually': True
            }
            
            return result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': str(e),
                'operation': operation
            }
            
            self.last_maintenance[f"manual_{operation}"] = {
                'timestamp': datetime.utcnow().isoformat(),
                'success': False,
                'error': str(e),
                'triggered_manually': True
            }
            
            logger.error(f"❌ Manual {operation} failed: {str(e)}")
            return error_result
    
    def get_scheduler_status(self) -> Dict[str, Any]:
        """Get current scheduler status and configuration"""
        return {
            'is_running': self.is_running,
            'config': self.config,
            'last_maintenance': self.last_maintenance,
            'next_scheduled_jobs': [
                {
                    'job': str(job.job_func),
                    'next_run': job.next_run.isoformat() if job.next_run else None,
                    'interval': str(job.interval)
                }
                for job in schedule.jobs
            ],
            'current_time': datetime.utcnow().isoformat(),
            'is_low_traffic_period': datetime.now().hour in self.config.get('low_traffic_hours', [])
        }
    
    def update_config(self, new_config: Dict[str, Any]):
        """Update scheduler configuration"""
        self.config.update(new_config)
        
        # Restart scheduler with new config
        if self.is_running:
            self.stop_scheduler()
            self.start_scheduler()
        
        logger.info("⚙️ Scheduler configuration updated")
    
    def get_maintenance_recommendations(self) -> Dict[str, Any]:
        """Get maintenance recommendations based on current database state"""
        return self.maintenance_manager.get_maintenance_schedule_recommendations()

# Global scheduler instance
maintenance_scheduler = None

def get_maintenance_scheduler(database_service, config: Optional[Dict[str, Any]] = None) -> MaintenanceScheduler:
    """Get or create the global maintenance scheduler instance"""
    global maintenance_scheduler
    if maintenance_scheduler is None:
        maintenance_scheduler = MaintenanceScheduler(database_service, config)
    return maintenance_scheduler