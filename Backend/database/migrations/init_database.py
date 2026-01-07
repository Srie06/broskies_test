"""
Database Initialization Script for BroskiesHub V3
Creates database, tables, indexes, and views
"""

import os
import sys
import logging
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent.parent
sys.path.append(str(backend_path))

from database.config import engine, create_database_if_not_exists, init_database, test_connection
from database.services.database_service import DatabaseService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    """Initialize the complete database system"""
    print("🚀 Initializing BroskiesHub V3 Database System")
    print("=" * 50)
    
    try:
        # Step 1: Create database if it doesn't exist
        print("📦 Creating database if needed...")
        if create_database_if_not_exists():
            print("✅ Database creation successful")
        else:
            print("❌ Database creation failed")
            return False
        
        # Step 2: Test connection
        print("🔌 Testing database connection...")
        success, message = test_connection()
        if success:
            print(f"✅ Connection successful: {message}")
        else:
            print(f"❌ Connection failed: {message}")
            return False
        
        # Step 3: Initialize tables and indexes
        print("🏗️ Creating tables and indexes...")
        if init_database():
            print("✅ Database initialization successful")
        else:
            print("❌ Database initialization failed")
            return False
        
        # Step 4: Create views and functions (from schema.sql)
        print("📊 Creating views and functions...")
        schema_file = Path(__file__).parent.parent / "schema.sql"
        if schema_file.exists():
            with open(schema_file, 'r') as f:
                schema_sql = f.read()
            
            # Execute schema SQL
            with engine.connect() as connection:
                # Split by semicolon and execute each statement
                statements = [stmt.strip() for stmt in schema_sql.split(';') if stmt.strip()]
                for stmt in statements:
                    if stmt and not stmt.startswith('--'):
                        try:
                            connection.execute(stmt)
                        except Exception as e:
                            # Skip errors for already existing objects
                            if "already exists" not in str(e).lower():
                                logger.warning(f"Schema execution warning: {str(e)}")
                
                connection.commit()
            print("✅ Views and functions created successfully")
        
        # Step 5: Verify setup
        print("🔍 Verifying database setup...")
        db_service = DatabaseService()
        stats = db_service.get_database_stats()
        
        print("✅ Database System Ready!")
        print("=" * 50)
        print("📊 Database Statistics:")
        print(f"   Total Users: {stats.get('total_users', 0)}")
        print(f"   Completed Scans: {stats.get('completed_scans', 0)}")
        print(f"   Completed Profiles: {stats.get('completed_profiles', 0)}")
        print(f"   Public Profiles: {stats.get('public_profiles', 0)}")
        print("=" * 50)
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {str(e)}")
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("🎉 BroskiesHub V3 Database System initialized successfully!")
        sys.exit(0)
    else:
        print("💥 Database initialization failed!")
        sys.exit(1)