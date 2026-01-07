"""
Production Database Configuration for BroskiesHub V3
Phase 10.1: Production deployment configuration and setup
"""

import os
import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

@dataclass
class ProductionDatabaseConfig:
    """Production database configuration settings"""
    
    # Database Connection
    host: str
    port: int
    database: str
    username: str
    password: str
    
    # SSL Configuration
    ssl_mode: str = "require"
    ssl_cert: Optional[str] = None
    ssl_key: Optional[str] = None
    ssl_ca: Optional[str] = None
    
    # Connection Pool Settings
    pool_size: int = 20
    max_overflow: int = 30
    pool_pre_ping: bool = True
    pool_recycle: int = 3600
    
    # Performance Settings
    statement_timeout: int = 30000  # 30 seconds
    idle_in_transaction_session_timeout: int = 60000  # 1 minute
    
    # Monitoring Settings
    enable_query_monitoring: bool = True
    slow_query_threshold: float = 0.1  # 100ms
    enable_connection_monitoring: bool = True
    
    # Maintenance Settings
    enable_auto_maintenance: bool = True
    maintenance_window_start: int = 2  # 2 AM
    maintenance_window_end: int = 5    # 5 AM
    
    # Caching Settings
    redis_url: str = "redis://localhost:6379/0"
    enable_caching: bool = True
    cache_ttl_default: int = 300  # 5 minutes
    
    # Backup Settings
    backup_enabled: bool = True
    backup_retention_days: int = 30
    backup_location: str = "/var/backups/broskieshub"

class ProductionConfigManager:
    """Manages production configuration and environment setup"""
    
    def __init__(self):
        self.config = self._load_production_config()
        self._validate_config()
    
    def _load_production_config(self) -> ProductionDatabaseConfig:
        """Load production configuration from environment variables"""
        
        # Required environment variables
        required_vars = [
            'POSTGRES_HOST',
            'POSTGRES_PORT', 
            'POSTGRES_DB',
            'POSTGRES_USER',
            'POSTGRES_PASSWORD'
        ]
        
        missing_vars = [var for var in required_vars if not os.getenv(var)]
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {missing_vars}")
        
        return ProductionDatabaseConfig(
            # Database connection
            host=os.getenv('POSTGRES_HOST'),
            port=int(os.getenv('POSTGRES_PORT', 5432)),
            database=os.getenv('POSTGRES_DB'),
            username=os.getenv('POSTGRES_USER'),
            password=os.getenv('POSTGRES_PASSWORD'),
            
            # SSL configuration
            ssl_mode=os.getenv('POSTGRES_SSL_MODE', 'require'),
            ssl_cert=os.getenv('POSTGRES_SSL_CERT'),
            ssl_key=os.getenv('POSTGRES_SSL_KEY'),
            ssl_ca=os.getenv('POSTGRES_SSL_CA'),
            
            # Connection pool
            pool_size=int(os.getenv('DB_POOL_SIZE', 20)),
            max_overflow=int(os.getenv('DB_MAX_OVERFLOW', 30)),
            pool_pre_ping=os.getenv('DB_POOL_PRE_PING', 'true').lower() == 'true',
            pool_recycle=int(os.getenv('DB_POOL_RECYCLE', 3600)),
            
            # Performance
            statement_timeout=int(os.getenv('DB_STATEMENT_TIMEOUT', 30000)),
            idle_in_transaction_session_timeout=int(os.getenv('DB_IDLE_TIMEOUT', 60000)),
            
            # Monitoring
            enable_query_monitoring=os.getenv('ENABLE_QUERY_MONITORING', 'true').lower() == 'true',
            slow_query_threshold=float(os.getenv('SLOW_QUERY_THRESHOLD', 0.1)),
            enable_connection_monitoring=os.getenv('ENABLE_CONNECTION_MONITORING', 'true').lower() == 'true',
            
            # Maintenance
            enable_auto_maintenance=os.getenv('ENABLE_AUTO_MAINTENANCE', 'true').lower() == 'true',
            maintenance_window_start=int(os.getenv('MAINTENANCE_WINDOW_START', 2)),
            maintenance_window_end=int(os.getenv('MAINTENANCE_WINDOW_END', 5)),
            
            # Caching
            redis_url=os.getenv('REDIS_URL', 'redis://localhost:6379/0'),
            enable_caching=os.getenv('ENABLE_CACHING', 'true').lower() == 'true',
            cache_ttl_default=int(os.getenv('CACHE_TTL_DEFAULT', 300)),
            
            # Backup
            backup_enabled=os.getenv('BACKUP_ENABLED', 'true').lower() == 'true',
            backup_retention_days=int(os.getenv('BACKUP_RETENTION_DAYS', 30)),
            backup_location=os.getenv('BACKUP_LOCATION', '/var/backups/broskieshub')
        )
    
    def _validate_config(self):
        """Validate production configuration"""
        config = self.config
        
        # Validate database connection parameters
        if not config.host:
            raise ValueError("Database host cannot be empty")
        
        if not (1 <= config.port <= 65535):
            raise ValueError(f"Invalid database port: {config.port}")
        
        if not config.database:
            raise ValueError("Database name cannot be empty")
        
        if not config.username:
            raise ValueError("Database username cannot be empty")
        
        if not config.password:
            raise ValueError("Database password cannot be empty")
        
        # Validate pool settings
        if config.pool_size < 1:
            raise ValueError(f"Pool size must be at least 1: {config.pool_size}")
        
        if config.max_overflow < 0:
            raise ValueError(f"Max overflow cannot be negative: {config.max_overflow}")
        
        # Validate maintenance window
        if not (0 <= config.maintenance_window_start <= 23):
            raise ValueError(f"Invalid maintenance window start: {config.maintenance_window_start}")
        
        if not (0 <= config.maintenance_window_end <= 23):
            raise ValueError(f"Invalid maintenance window end: {config.maintenance_window_end}")
        
        # Validate SSL configuration
        if config.ssl_mode not in ['disable', 'allow', 'prefer', 'require', 'verify-ca', 'verify-full']:
            raise ValueError(f"Invalid SSL mode: {config.ssl_mode}")
        
        logger.info("✅ Production configuration validated successfully")
    
    def get_database_url(self) -> str:
        """Generate database URL for SQLAlchemy"""
        config = self.config
        
        # Build connection URL
        url = f"postgresql://{config.username}:{config.password}@{config.host}:{config.port}/{config.database}"
        
        # Add SSL parameters
        params = []
        if config.ssl_mode != 'disable':
            params.append(f"sslmode={config.ssl_mode}")
            
            if config.ssl_cert:
                params.append(f"sslcert={config.ssl_cert}")
            
            if config.ssl_key:
                params.append(f"sslkey={config.ssl_key}")
            
            if config.ssl_ca:
                params.append(f"sslrootcert={config.ssl_ca}")
        
        # Add performance parameters
        params.extend([
            f"statement_timeout={config.statement_timeout}",
            f"idle_in_transaction_session_timeout={config.idle_in_transaction_session_timeout}"
        ])
        
        if params:
            url += "?" + "&".join(params)
        
        return url
    
    def get_engine_config(self) -> Dict[str, Any]:
        """Get SQLAlchemy engine configuration"""
        return {
            'pool_size': self.config.pool_size,
            'max_overflow': self.config.max_overflow,
            'pool_pre_ping': self.config.pool_pre_ping,
            'pool_recycle': self.config.pool_recycle,
            'echo': False,  # Disable SQL logging in production
            'echo_pool': False,
            'pool_timeout': 30,
            'connect_args': {
                'connect_timeout': 10,
                'application_name': 'broskieshub_v3'
            }
        }
    
    def create_production_database_service(self):
        """Create production-configured database service"""
        from database.services.database_service import DatabaseService
        from database.cache.redis_cache import get_cached_db_service
        
        # Create database service with production config
        db_url = self.get_database_url()
        db_service = DatabaseService(db_url)
        
        # Apply production engine configuration
        engine_config = self.get_engine_config()
        for key, value in engine_config.items():
            if hasattr(db_service.engine.pool, key):
                setattr(db_service.engine.pool, key, value)
        
        # Wrap with caching if enabled
        if self.config.enable_caching:
            try:
                cached_service = get_cached_db_service(db_service, self.config.redis_url)
                logger.info("✅ Production database service created with caching")
                return cached_service
            except Exception as e:
                logger.warning(f"⚠️ Caching unavailable, using direct database service: {str(e)}")
                return db_service
        else:
            logger.info("✅ Production database service created without caching")
            return db_service
    
    def setup_maintenance_scheduler(self, db_service):
        """Set up production maintenance scheduler"""
        if not self.config.enable_auto_maintenance:
            logger.info("⏭️ Auto maintenance disabled in production config")
            return None
        
        try:
            from database.maintenance.maintenance_scheduler import get_maintenance_scheduler
            
            # Create maintenance configuration
            maintenance_config = {
                'timezone': 'UTC',
                'low_traffic_hours': list(range(
                    self.config.maintenance_window_start,
                    self.config.maintenance_window_end + 1
                )),
                'schedules': {
                    'vacuum_analyze': {
                        'frequency': 'daily',
                        'time': f'{self.config.maintenance_window_start:02d}:30',
                        'enabled': True
                    },
                    'update_statistics': {
                        'frequency': 'daily', 
                        'time': f'{self.config.maintenance_window_start:02d}:00',
                        'enabled': True
                    },
                    'reindex': {
                        'frequency': 'weekly',
                        'day': 'sunday',
                        'time': f'{self.config.maintenance_window_start + 1:02d}:00',
                        'enabled': True
                    },
                    'cleanup_audit_logs': {
                        'frequency': 'weekly',
                        'day': 'saturday',
                        'time': f'{self.config.maintenance_window_start:02d}:15',
                        'enabled': True,
                        'retention_days': 90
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
            
            scheduler = get_maintenance_scheduler(db_service, maintenance_config)
            logger.info(f"✅ Production maintenance scheduler configured (window: {self.config.maintenance_window_start:02d}:00-{self.config.maintenance_window_end:02d}:00)")
            
            return scheduler
            
        except Exception as e:
            logger.error(f"❌ Failed to setup maintenance scheduler: {str(e)}")
            return None
    
    def export_config_summary(self) -> Dict[str, Any]:
        """Export configuration summary for documentation"""
        config = self.config
        
        return {
            'database': {
                'host': config.host,
                'port': config.port,
                'database': config.database,
                'ssl_mode': config.ssl_mode,
                'ssl_enabled': config.ssl_mode != 'disable'
            },
            'connection_pool': {
                'pool_size': config.pool_size,
                'max_overflow': config.max_overflow,
                'pool_pre_ping': config.pool_pre_ping,
                'pool_recycle_seconds': config.pool_recycle
            },
            'performance': {
                'statement_timeout_ms': config.statement_timeout,
                'idle_timeout_ms': config.idle_in_transaction_session_timeout,
                'query_monitoring_enabled': config.enable_query_monitoring,
                'slow_query_threshold_ms': config.slow_query_threshold * 1000
            },
            'maintenance': {
                'auto_maintenance_enabled': config.enable_auto_maintenance,
                'maintenance_window': f"{config.maintenance_window_start:02d}:00-{config.maintenance_window_end:02d}:00 UTC"
            },
            'caching': {
                'enabled': config.enable_caching,
                'redis_url': config.redis_url.split('@')[-1] if '@' in config.redis_url else config.redis_url,  # Hide credentials
                'default_ttl_seconds': config.cache_ttl_default
            },
            'backup': {
                'enabled': config.backup_enabled,
                'retention_days': config.backup_retention_days,
                'location': config.backup_location
            }
        }

# Global production config instance
_production_config = None

def get_production_config() -> ProductionConfigManager:
    """Get or create production configuration manager"""
    global _production_config
    if _production_config is None:
        _production_config = ProductionConfigManager()
    return _production_config

def create_production_services():
    """Create all production services with proper configuration"""
    config_manager = get_production_config()
    
    # Create database service
    db_service = config_manager.create_production_database_service()
    
    # Setup maintenance scheduler
    scheduler = config_manager.setup_maintenance_scheduler(db_service)
    
    # Start scheduler if created
    if scheduler:
        try:
            scheduler.start_scheduler()
            logger.info("✅ Production maintenance scheduler started")
        except Exception as e:
            logger.error(f"❌ Failed to start maintenance scheduler: {str(e)}")
    
    return {
        'database_service': db_service,
        'maintenance_scheduler': scheduler,
        'config': config_manager.config
    }

def validate_production_environment():
    """Validate production environment and configuration"""
    logger.info("🔍 Validating production environment...")
    
    try:
        # Load and validate configuration
        config_manager = get_production_config()
        
        # Test database connection
        db_service = config_manager.create_production_database_service()
        success, message = db_service.test_connection()
        
        if not success:
            raise Exception(f"Database connection failed: {message}")
        
        # Test Redis connection if caching enabled
        if config_manager.config.enable_caching:
            try:
                from database.cache.redis_cache import get_redis_cache
                cache = get_redis_cache(config_manager.config.redis_url)
                
                if not cache.redis_client:
                    logger.warning("⚠️ Redis connection failed, caching will be disabled")
                else:
                    logger.info("✅ Redis connection validated")
                    
            except Exception as e:
                logger.warning(f"⚠️ Redis validation failed: {str(e)}")
        
        # Validate backup location if enabled
        if config_manager.config.backup_enabled:
            backup_path = Path(config_manager.config.backup_location)
            if not backup_path.exists():
                logger.warning(f"⚠️ Backup location does not exist: {backup_path}")
            elif not backup_path.is_dir():
                logger.warning(f"⚠️ Backup location is not a directory: {backup_path}")
            else:
                logger.info("✅ Backup location validated")
        
        logger.info("✅ Production environment validation completed")
        return True
        
    except Exception as e:
        logger.error(f"❌ Production environment validation failed: {str(e)}")
        return False

class ProductionDatabaseManager:
    """Production database manager with comprehensive monitoring and management"""
    
    def __init__(self):
        self.config_manager = get_production_config()
        self.db_service = None
        self.maintenance_scheduler = None
        self._initialize_services()
    
    def _initialize_services(self):
        """Initialize all production services"""
        try:
            services = create_production_services()
            self.db_service = services['database_service']
            self.maintenance_scheduler = services['maintenance_scheduler']
            logger.info("✅ Production database manager initialized")
        except Exception as e:
            logger.error(f"❌ Failed to initialize production services: {str(e)}")
            raise
    
    def get_database_service(self):
        """Get the production database service"""
        return self.db_service
    
    def get_maintenance_scheduler(self):
        """Get the maintenance scheduler"""
        return self.maintenance_scheduler
    
    def get_config(self):
        """Get the production configuration"""
        return self.config_manager.config
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get comprehensive health status"""
        try:
            # Test database connection
            db_success, db_message = self.db_service.test_connection()
            
            # Get database stats
            db_stats = self.db_service.get_database_stats() if db_success else {}
            
            # Get maintenance status
            maintenance_status = {}
            if self.maintenance_scheduler:
                maintenance_status = self.maintenance_scheduler.get_scheduler_status()
            
            # Get cache status
            cache_status = {}
            if hasattr(self.db_service, 'cache'):
                cache_status = self.db_service.cache.get_stats()
            
            return {
                'overall_status': 'healthy' if db_success else 'unhealthy',
                'database': {
                    'status': 'connected' if db_success else 'disconnected',
                    'message': db_message,
                    'stats': db_stats
                },
                'maintenance': {
                    'scheduler_running': maintenance_status.get('is_running', False),
                    'last_maintenance': maintenance_status.get('last_maintenance', {}),
                    'next_scheduled': maintenance_status.get('next_scheduled_jobs', [])
                },
                'cache': {
                    'enabled': bool(cache_status),
                    'stats': cache_status
                },
                'configuration': self.config_manager.export_config_summary(),
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting health status: {str(e)}")
            return {
                'overall_status': 'error',
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }
    
    def restart_services(self):
        """Restart all production services"""
        logger.info("🔄 Restarting production services...")
        
        try:
            # Stop maintenance scheduler if running
            if self.maintenance_scheduler:
                self.maintenance_scheduler.stop_scheduler()
            
            # Reinitialize services
            self._initialize_services()
            
            logger.info("✅ Production services restarted successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to restart services: {str(e)}")
            return False

# Global production database manager instance
_production_db_manager = None

def get_production_db_manager() -> ProductionDatabaseManager:
    """Get or create production database manager"""
    global _production_db_manager
    if _production_db_manager is None:
        _production_db_manager = ProductionDatabaseManager()
    return _production_db_manager

def initialize_production_database():
    """Initialize production database with all services"""
    return get_production_db_manager()