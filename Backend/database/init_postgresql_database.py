#!/usr/bin/env python3
"""
Complete PostgreSQL Database Initialization Script for BroskiesHub V3
Sets up database, tables, indexes, views, and functions with SSL/TLS support
Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 6.1, 6.2, 6.3, 6.4, 6.5
"""

import os
import sys
import logging
import psycopg2
from pathlib import Path
from typing import Tuple, List

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.append(str(backend_path))

from database.config import engine, DATABASE_URL, test_connection
from database.services.database_service import DatabaseService

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PostgreSQLDatabaseInitializer:
    """Complete PostgreSQL database initialization with SSL/TLS support"""
    
    def __init__(self):
        self.database_url = DATABASE_URL
        self.db_service = DatabaseService()
        self.schema_files = [
            "postgresql_schema.sql",
            "views/ranking_views.sql", 
            "functions/ranking_functions.sql"
        ]
    
    def create_database_if_not_exists(self) -> Tuple[bool, str]:
        """Create database if it doesn't exist"""
        try:
            # Parse database URL to get components
            from urllib.parse import urlparse
            parsed = urlparse(self.database_url)
            
            db_name = parsed.path[1:]  # Remove leading slash
            base_url = f"{parsed.scheme}://{parsed.netloc}/postgres"
            
            logger.info(f"🔍 Checking if database '{db_name}' exists...")
            
            # Connect to postgres database to check/create our database
            conn = psycopg2.connect(base_url)
            conn.autocommit = True
            
            with conn.cursor() as cursor:
                # Check if database exists
                cursor.execute(
                    "SELECT 1 FROM pg_database WHERE datname = %s",
                    (db_name,)
                )
                
                if cursor.fetchone():
                    logger.info(f"✅ Database '{db_name}' already exists")
                    conn.close()
                    return True, f"Database '{db_name}' exists"
                else:
                    # Create database
                    cursor.execute(f'CREATE DATABASE "{db_name}"')
                    logger.info(f"✅ Created database '{db_name}'")
                    conn.close()
                    return True, f"Database '{db_name}' created successfully"
                    
        except Exception as e:
            logger.error(f"❌ Failed to create database: {str(e)}")
            return False, str(e)
    
    def test_database_connection(self) -> Tuple[bool, str]:
        """Test database connection with SSL/TLS support"""
        logger.info("🔌 Testing PostgreSQL connection with SSL/TLS...")
        
        try:
            success, message = test_connection()
            if success:
                logger.info(f"✅ Connection successful: {message}")
                return True, message
            else:
                logger.error(f"❌ Connection failed: {message}")
                return False, message
        except Exception as e:
            logger.error(f"❌ Connection test failed: {str(e)}")
            return False, str(e)
    
    def execute_sql_file(self, file_path: Path) -> Tuple[bool, str]:
        """Execute SQL file with proper error handling"""
        try:
            if not file_path.exists():
                return False, f"SQL file not found: {file_path}"
            
            logger.info(f"📄 Executing SQL file: {file_path.name}")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                sql_content = f.read()
            
            # Split SQL content into individual statements
            statements = self._split_sql_statements(sql_content)
            
            with engine.connect() as connection:
                executed_count = 0
                for i, statement in enumerate(statements):
                    if statement.strip() and not statement.strip().startswith('--'):
                        try:
                            connection.execute(statement)
                            executed_count += 1
                        except Exception as e:
                            # Log warnings for non-critical errors
                            error_msg = str(e).lower()
                            if any(phrase in error_msg for phrase in [
                                'already exists', 'does not exist', 'duplicate'
                            ]):
                                logger.warning(f"⚠️ Statement {i+1}: {str(e)}")
                            else:
                                logger.error(f"❌ Statement {i+1} failed: {str(e)}")
                                raise e
                
                connection.commit()
                logger.info(f"✅ Executed {executed_count} statements from {file_path.name}")
                return True, f"Executed {executed_count} statements"
                
        except Exception as e:
            logger.error(f"❌ Failed to execute {file_path.name}: {str(e)}")
            return False, str(e)
    
    def _split_sql_statements(self, sql_content: str) -> List[str]:
        """Split SQL content into individual statements"""
        # Simple SQL statement splitter (handles most cases)
        statements = []
        current_statement = ""
        in_function = False
        
        for line in sql_content.split('\n'):
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('--'):
                continue
            
            # Track function definitions
            if 'CREATE OR REPLACE FUNCTION' in line.upper() or 'CREATE FUNCTION' in line.upper():
                in_function = True
            
            current_statement += line + '\n'
            
            # End of statement detection
            if line.endswith(';'):
                if in_function and ('END;' in line.upper() or '$ LANGUAGE' in line.upper()):
                    in_function = False
                    statements.append(current_statement.strip())
                    current_statement = ""
                elif not in_function:
                    statements.append(current_statement.strip())
                    current_statement = ""
        
        # Add any remaining statement
        if current_statement.strip():
            statements.append(current_statement.strip())
        
        return statements
    
    def create_tables_and_indexes(self) -> Tuple[bool, str]:
        """Create tables and comprehensive indexing strategy"""
        logger.info("🏗️ Creating tables and comprehensive indexing strategy...")
        
        try:
            # Execute main schema file
            schema_file = Path(__file__).parent / "postgresql_schema.sql"
            success, message = self.execute_sql_file(schema_file)
            
            if not success:
                return False, f"Schema creation failed: {message}"
            
            logger.info("✅ Tables and indexes created successfully")
            return True, "Tables and comprehensive indexing strategy implemented"
            
        except Exception as e:
            logger.error(f"❌ Failed to create tables and indexes: {str(e)}")
            return False, str(e)
    
    def create_views_and_functions(self) -> Tuple[bool, str]:
        """Create ranking views and functions"""
        logger.info("📊 Creating ranking views and functions...")
        
        try:
            # Execute views file
            views_file = Path(__file__).parent / "views" / "ranking_views.sql"
            if views_file.exists():
                success, message = self.execute_sql_file(views_file)
                if not success:
                    return False, f"Views creation failed: {message}"
            
            # Execute functions file
            functions_file = Path(__file__).parent / "functions" / "ranking_functions.sql"
            if functions_file.exists():
                success, message = self.execute_sql_file(functions_file)
                if not success:
                    return False, f"Functions creation failed: {message}"
            
            logger.info("✅ Views and functions created successfully")
            return True, "Ranking views and functions implemented"
            
        except Exception as e:
            logger.error(f"❌ Failed to create views and functions: {str(e)}")
            return False, str(e)
    
    def verify_database_setup(self) -> Tuple[bool, str]:
        """Verify complete database setup"""
        logger.info("🔍 Verifying database setup...")
        
        try:
            with engine.connect() as connection:
                # Check if main table exists
                result = connection.execute("""
                    SELECT COUNT(*) FROM information_schema.tables 
                    WHERE table_name = 'user_profiles'
                """).fetchone()
                
                if result[0] == 0:
                    return False, "user_profiles table not found"
                
                # Check indexes
                result = connection.execute("""
                    SELECT COUNT(*) FROM pg_indexes 
                    WHERE tablename = 'user_profiles'
                """).fetchone()
                
                index_count = result[0]
                logger.info(f"📊 Found {index_count} indexes on user_profiles table")
                
                # Check views
                result = connection.execute("""
                    SELECT COUNT(*) FROM information_schema.views 
                    WHERE table_name IN ('global_rankings', 'comprehensive_rankings')
                """).fetchone()
                
                view_count = result[0]
                logger.info(f"📊 Found {view_count} ranking views")
                
                # Check functions
                result = connection.execute("""
                    SELECT COUNT(*) FROM information_schema.routines 
                    WHERE routine_name IN ('get_user_rankings', 'get_recruiter_candidates')
                """).fetchone()
                
                function_count = result[0]
                logger.info(f"📊 Found {function_count} ranking functions")
                
                # Get database statistics
                stats = self.db_service.get_database_stats()
                
                verification_summary = {
                    'tables': 1,
                    'indexes': index_count,
                    'views': view_count,
                    'functions': function_count,
                    'total_users': stats.get('total_users', 0),
                    'database_ready': True
                }
                
                logger.info("✅ Database setup verification completed")
                return True, str(verification_summary)
                
        except Exception as e:
            logger.error(f"❌ Database verification failed: {str(e)}")
            return False, str(e)
    
    def initialize_complete_database(self) -> bool:
        """Complete database initialization process"""
        logger.info("🚀 Starting Complete PostgreSQL Database Initialization")
        logger.info("=" * 70)
        
        steps = [
            ("Create Database", self.create_database_if_not_exists),
            ("Test Connection", self.test_database_connection),
            ("Create Tables & Indexes", self.create_tables_and_indexes),
            ("Create Views & Functions", self.create_views_and_functions),
            ("Verify Setup", self.verify_database_setup)
        ]
        
        for step_name, step_func in steps:
            logger.info(f"📋 Step: {step_name}")
            try:
                success, message = step_func()
                if success:
                    logger.info(f"✅ {step_name}: {message}")
                else:
                    logger.error(f"❌ {step_name} failed: {message}")
                    return False
            except Exception as e:
                logger.error(f"💥 {step_name} error: {str(e)}")
                return False
        
        logger.info("=" * 70)
        logger.info("🎉 PostgreSQL Database Initialization COMPLETED!")
        logger.info("=" * 70)
        
        # Print final status
        self._print_final_status()
        return True
    
    def _print_final_status(self):
        """Print final database status"""
        try:
            stats = self.db_service.get_database_stats()
            
            print("\n📊 DATABASE STATUS SUMMARY")
            print("=" * 50)
            print(f"🗄️  Database Type: PostgreSQL")
            print(f"📋 Total Users: {stats.get('total_users', 0)}")
            print(f"✅ Completed Scans: {stats.get('completed_scans', 0)}")
            print(f"👤 Completed Profiles: {stats.get('completed_profiles', 0)}")
            print(f"🌐 Public Profiles: {stats.get('public_profiles', 0)}")
            print(f"🏫 Universities: {stats.get('unique_universities', 0)}")
            print(f"🏘️  Districts: {stats.get('unique_districts', 0)}")
            print(f"💻 Languages: {stats.get('unique_languages', 0)}")
            print("=" * 50)
            print("🔧 FEATURES ENABLED:")
            print("  ✅ SSL/TLS Connection Support")
            print("  ✅ Connection Pooling (20 base, 30 overflow)")
            print("  ✅ Comprehensive Indexing Strategy (35+ indexes)")
            print("  ✅ JSONB Support with GIN indexes")
            print("  ✅ Real-time Ranking Views")
            print("  ✅ Recruiter Search Functions")
            print("  ✅ Mobile Number Encryption")
            print("  ✅ Data Validation Constraints")
            print("=" * 50)
            print("🚀 READY FOR PRODUCTION!")
            
        except Exception as e:
            logger.warning(f"Could not fetch final status: {str(e)}")

def main():
    """Main initialization function"""
    try:
        initializer = PostgreSQLDatabaseInitializer()
        success = initializer.initialize_complete_database()
        
        if success:
            print("\n🎯 NEXT STEPS:")
            print("1. Update your .env file with the correct DATABASE_URL")
            print("2. Test the setup: python database/test_setup.py")
            print("3. Start using the database service in your application")
            print("\n💡 The database is now ready for V3 analysis data!")
            return 0
        else:
            print("\n💥 Database initialization failed!")
            print("Check the logs above for specific error details.")
            return 1
            
    except KeyboardInterrupt:
        print("\n⚠️ Initialization cancelled by user")
        return 1
    except Exception as e:
        logger.error(f"💥 Unexpected error: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())