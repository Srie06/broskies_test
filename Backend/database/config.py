"""
PostgreSQL Database Configuration for BroskiesHub V3
Enhanced configuration with connection pooling and SSL support
"""

import os
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

# Database configuration
DATABASE_URL = os.getenv(
    'DATABASE_URL', 
    'postgresql://postgres:password@localhost:5432/broskieshub_v3'
)

# Import SSL configuration
try:
    from database.ssl_config import get_ssl_connection_args
    ssl_args = get_ssl_connection_args()
except ImportError:
    # Fallback SSL configuration
    ssl_args = {
        "sslmode": "prefer",
        "connect_timeout": 10,
        "application_name": "BroskiesHub_V3"
    }

# Create SQLAlchemy engine with optimized connection pooling and SSL/TLS
engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,                    # Number of connections to maintain in pool
    max_overflow=30,                 # Additional connections beyond pool_size
    pool_pre_ping=True,              # Validate connections before use
    pool_recycle=3600,               # Recycle connections every hour
    echo=False,                      # Set to True for SQL debugging
    connect_args=ssl_args            # SSL/TLS configuration
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Create declarative base for models
Base = declarative_base()

def get_db():
    """
    Database session dependency for FastAPI
    Provides automatic session cleanup
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def test_connection():
    """Test database connection and return status"""
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            logger.info(f"✅ Database connection successful: {version}")
            return True, version
    except Exception as e:
        logger.error(f"❌ Database connection failed: {str(e)}")
        return False, str(e)

def create_database_if_not_exists():
    """Create database if it doesn't exist"""
    try:
        # Extract database name from URL
        db_name = DATABASE_URL.split('/')[-1]
        base_url = DATABASE_URL.rsplit('/', 1)[0]
        
        # Connect to postgres database to create our database
        temp_engine = create_engine(f"{base_url}/postgres")
        
        with temp_engine.connect() as connection:
            # Check if database exists
            result = connection.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :db_name"),
                {"db_name": db_name}
            )
            
            if not result.fetchone():
                # Create database
                connection.execute(text("COMMIT"))  # End any transaction
                connection.execute(text(f"CREATE DATABASE {db_name}"))
                logger.info(f"✅ Created database: {db_name}")
            else:
                logger.info(f"✅ Database already exists: {db_name}")
                
        temp_engine.dispose()
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to create database: {str(e)}")
        return False

def init_database():
    """Initialize database with tables and indexes"""
    try:
        # Import models to register them with Base
        from database.models.user_profile import UserProfile
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables created successfully")
        
        # Create indexes
        create_indexes()
        
        return True
    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {str(e)}")
        return False

def create_indexes():
    """Create comprehensive indexing strategy"""
    try:
        with engine.connect() as connection:
            # Core ranking indexes (B-Tree for fast sorting)
            indexes = [
                # Primary indexes for instant profile loading
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_user_profiles_github_username ON user_profiles(github_username)",
                
                # Ranking indexes (B-Tree for fast sorting) - Core ranking fields
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_overall_score ON user_profiles(overall_score DESC) WHERE scan_completed = TRUE",
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_university_score ON user_profiles(university, overall_score DESC) WHERE scan_completed = TRUE AND university IS NOT NULL",
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_district_score ON user_profiles(district, overall_score DESC) WHERE scan_completed = TRUE AND district IS NOT NULL",
                
                # Multi-dimensional ranking indexes for complex queries
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_university_district_score ON user_profiles(university, district, overall_score DESC) WHERE scan_completed = TRUE AND university IS NOT NULL AND district IS NOT NULL",
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_work_status_score ON user_profiles(work_status, overall_score DESC) WHERE scan_completed = TRUE AND work_status IS NOT NULL",
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_graduation_year_score ON user_profiles(graduation_year, overall_score DESC) WHERE scan_completed = TRUE AND graduation_year IS NOT NULL",
                
                # Language-based ranking indexes
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_primary_language_score ON user_profiles(primary_language, overall_score DESC) WHERE scan_completed = TRUE AND primary_language IS NOT NULL",
                
                # Search indexes for recruiter portal
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_company ON user_profiles(company) WHERE company IS NOT NULL AND is_public = TRUE",
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_full_name ON user_profiles(full_name) WHERE full_name IS NOT NULL AND is_public = TRUE",
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_university ON user_profiles(university) WHERE university IS NOT NULL",
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_district ON user_profiles(district) WHERE district IS NOT NULL",
                
                # Code metrics indexes for filtering
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_total_stars ON user_profiles(total_stars DESC) WHERE scan_completed = TRUE",
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_total_commits ON user_profiles(total_commits DESC) WHERE scan_completed = TRUE",
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_language_count ON user_profiles(language_count DESC) WHERE scan_completed = TRUE",
                
                # JSONB indexes for complex queries
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_v3_analysis_gin ON user_profiles USING GIN(v3_analysis_data)",
                
                # Specific JSONB path indexes for common queries
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_languages ON user_profiles USING GIN((v3_analysis_data->'languages'))",
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_repositories ON user_profiles USING GIN((v3_analysis_data->'repositories'))",
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_code_metrics ON user_profiles USING GIN((v3_analysis_data->'code_metrics'))",
                
                # Composite indexes for recruiter searches
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_recruiter_search ON user_profiles(university, work_status, primary_language, overall_score DESC) WHERE scan_completed = TRUE AND is_public = TRUE AND profile_completed = TRUE",
                
                # Temporal indexes
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_scan_date ON user_profiles(scan_date DESC)",
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_updated_at ON user_profiles(updated_at DESC)",
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_github_created_on ON user_profiles(github_created_on DESC)",
                
                # Status-based indexes
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_profile_completed ON user_profiles(profile_completed, overall_score DESC) WHERE scan_completed = TRUE",
                "CREATE INDEX IF NOT EXISTS idx_user_profiles_public_profiles ON user_profiles(is_public, overall_score DESC) WHERE scan_completed = TRUE AND profile_completed = TRUE"
            ]
            
            for index_sql in indexes:
                try:
                    connection.execute(text(index_sql))
                    logger.info(f"✅ Created index: {index_sql.split('idx_')[1].split(' ')[0] if 'idx_' in index_sql else 'index'}")
                except Exception as e:
                    logger.warning(f"⚠️ Index creation warning: {str(e)}")
            
            connection.commit()
            logger.info("✅ All indexes created successfully")
            
    except Exception as e:
        logger.error(f"❌ Failed to create indexes: {str(e)}")
        raise e

def get_database_stats():
    """Get database statistics for monitoring"""
    try:
        with engine.connect() as connection:
            stats = {}
            
            # Table size
            result = connection.execute(text("""
                SELECT 
                    pg_size_pretty(pg_total_relation_size('user_profiles')) as table_size,
                    pg_size_pretty(pg_relation_size('user_profiles')) as data_size,
                    pg_size_pretty(pg_total_relation_size('user_profiles') - pg_relation_size('user_profiles')) as index_size
            """))
            size_info = result.fetchone()
            
            if size_info:
                stats.update({
                    'table_size': size_info.table_size,
                    'data_size': size_info.data_size,
                    'index_size': size_info.index_size
                })
            
            # Connection stats
            result = connection.execute(text("""
                SELECT 
                    count(*) as total_connections,
                    count(*) FILTER (WHERE state = 'active') as active_connections,
                    count(*) FILTER (WHERE state = 'idle') as idle_connections
                FROM pg_stat_activity 
                WHERE datname = current_database()
            """))
            conn_info = result.fetchone()
            
            if conn_info:
                stats.update({
                    'total_connections': conn_info.total_connections,
                    'active_connections': conn_info.active_connections,
                    'idle_connections': conn_info.idle_connections
                })
            
            return stats
            
    except Exception as e:
        logger.error(f"❌ Failed to get database stats: {str(e)}")
        return {}

if __name__ == "__main__":
    # Test database connection
    success, message = test_connection()
    if success:
        print(f"✅ Database connection successful")
        print(f"PostgreSQL Version: {message}")
    else:
        print(f"❌ Database connection failed: {message}")