"""
Table Inspector for BroskiesHub V3 Database
Shows table structure, columns, indexes, and sample data
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.append(str(backend_path))

from database.services.database_service import get_db_service
from database.models.user_profile import UserProfile
from sqlalchemy import inspect, text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def inspect_table_structure():
    """Inspect and display the user_profiles table structure"""
    print("🔍 BroskiesHub V3 Database Table Inspector")
    print("=" * 60)
    
    try:
        db = get_db_service()
        
        # Test connection
        success, message = db.test_connection()
        if not success:
            print(f"❌ Database connection failed: {message}")
            return False
        
        print(f"✅ Connected to: {message}")
        print()
        
        with db.SessionLocal() as session:
            # Get table inspector
            inspector = inspect(db.engine)
            
            # Show all tables
            print("📋 Available Tables:")
            tables = inspector.get_table_names()
            for table in tables:
                print(f"   • {table}")
            print()
            
            # Show user_profiles table structure
            if 'user_profiles' in tables:
                print("🏗️ user_profiles Table Structure:")
                print("-" * 60)
                
                columns = inspector.get_columns('user_profiles')
                
                print(f"{'Column Name':<25} {'Type':<20} {'Nullable':<10} {'Default'}")
                print("-" * 80)
                
                for col in columns:
                    col_name = col['name']
                    col_type = str(col['type'])
                    nullable = "YES" if col['nullable'] else "NO"
                    default = str(col['default']) if col['default'] else ""
                    
                    print(f"{col_name:<25} {col_type:<20} {nullable:<10} {default}")
                
                print()
                
                # Show indexes
                print("📊 Indexes:")
                print("-" * 40)
                indexes = inspector.get_indexes('user_profiles')
                
                for idx in indexes:
                    idx_name = idx['name']
                    idx_columns = ', '.join(idx['column_names'])
                    unique = "UNIQUE" if idx['unique'] else "INDEX"
                    print(f"   {unique}: {idx_name}")
                    print(f"      Columns: {idx_columns}")
                    print()
                
                # Show constraints
                print("🔒 Constraints:")
                print("-" * 40)
                
                # Primary key
                pk = inspector.get_pk_constraint('user_profiles')
                if pk:
                    print(f"   PRIMARY KEY: {', '.join(pk['constrained_columns'])}")
                
                # Foreign keys
                fks = inspector.get_foreign_keys('user_profiles')
                for fk in fks:
                    print(f"   FOREIGN KEY: {fk['name']}")
                    print(f"      {fk['constrained_columns']} -> {fk['referred_table']}.{fk['referred_columns']}")
                
                # Check constraints
                checks = inspector.get_check_constraints('user_profiles')
                for check in checks:
                    print(f"   CHECK: {check['name']}")
                    print(f"      {check['sqltext']}")
                
                print()
                
                # Show table statistics
                print("📈 Table Statistics:")
                print("-" * 40)
                
                # Row count
                row_count = session.query(UserProfile).count()
                print(f"   Total Records: {row_count}")
                
                if row_count > 0:
                    # Completed scans
                    completed_scans = session.query(UserProfile).filter(
                        UserProfile.scan_completed == True
                    ).count()
                    print(f"   Completed Scans: {completed_scans}")
                    
                    # Completed profiles
                    completed_profiles = session.query(UserProfile).filter(
                        UserProfile.profile_completed == True
                    ).count()
                    print(f"   Completed Profiles: {completed_profiles}")
                    
                    # Public profiles
                    public_profiles = session.query(UserProfile).filter(
                        UserProfile.is_public == True
                    ).count()
                    print(f"   Public Profiles: {public_profiles}")
                
                # Table size
                result = session.execute(text("""
                    SELECT 
                        pg_size_pretty(pg_total_relation_size('user_profiles')) as total_size,
                        pg_size_pretty(pg_relation_size('user_profiles')) as table_size,
                        pg_size_pretty(pg_total_relation_size('user_profiles') - pg_relation_size('user_profiles')) as index_size
                """)).fetchone()
                
                if result:
                    print(f"   Total Size: {result.total_size}")
                    print(f"   Table Size: {result.table_size}")
                    print(f"   Index Size: {result.index_size}")
                
                print()
                
                # Show sample data if available
                if row_count > 0:
                    print("📄 Sample Data (First 3 Records):")
                    print("-" * 60)
                    
                    sample_users = session.query(UserProfile).limit(3).all()
                    
                    for i, user in enumerate(sample_users, 1):
                        print(f"   Record {i}:")
                        print(f"      Username: {user.github_username}")
                        print(f"      Full Name: {user.full_name or 'Not set'}")
                        print(f"      University: {user.university or 'Not set'}")
                        print(f"      Overall Score: {user.overall_score or 'Not scored'}")
                        print(f"      Primary Language: {user.primary_language or 'Not set'}")
                        print(f"      Scan Completed: {user.scan_completed}")
                        print(f"      Profile Completed: {user.profile_completed}")
                        print()
                
                # Show JSONB structure example
                if row_count > 0:
                    user_with_data = session.query(UserProfile).filter(
                        UserProfile.v3_analysis_data.isnot(None)
                    ).first()
                    
                    if user_with_data and user_with_data.v3_analysis_data:
                        print("🔍 JSONB Structure Example:")
                        print("-" * 60)
                        
                        v3_data = user_with_data.v3_analysis_data
                        
                        print("   Available JSONB Keys:")
                        for key in v3_data.keys():
                            if isinstance(v3_data[key], list):
                                print(f"      • {key}: Array with {len(v3_data[key])} items")
                            elif isinstance(v3_data[key], dict):
                                print(f"      • {key}: Object with {len(v3_data[key])} properties")
                            else:
                                print(f"      • {key}: {type(v3_data[key]).__name__}")
                        
                        # Show languages if available
                        if 'languages' in v3_data and v3_data['languages']:
                            print(f"\n   Languages ({len(v3_data['languages'])} total):")
                            for lang in v3_data['languages'][:3]:  # Show first 3
                                print(f"      • {lang.get('name', 'Unknown')}: {lang.get('percentage', 0)}%")
                        
                        # Show repositories if available
                        if 'repositories' in v3_data and v3_data['repositories']:
                            print(f"\n   Repositories ({len(v3_data['repositories'])} total):")
                            for repo in v3_data['repositories'][:3]:  # Show first 3
                                print(f"      • {repo.get('name', 'Unknown')}: {repo.get('stars', 0)} stars")
                
            else:
                print("❌ user_profiles table not found!")
                return False
        
        print("\n✅ Table inspection completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error inspecting table: {str(e)}")
        return False

def main():
    """Run table inspection"""
    success = inspect_table_structure()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()