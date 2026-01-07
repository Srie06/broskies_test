#!/usr/bin/env python3
"""
Data Migration Utility for JSON to PostgreSQL Transition - Phase 5.7
Migrates existing JSON files to PostgreSQL database
"""

import sys
from pathlib import Path
import json
import logging
from typing import Dict, Any, List, Tuple
import time
from datetime import datetime

# Add backend to path
backend_path = Path(__file__).parent.parent.parent
sys.path.append(str(backend_path))

from database.services.database_service import get_db_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JSONToPostgreSQLMigrator:
    """Migrates JSON analysis results to PostgreSQL database"""
    
    def __init__(self, json_directory: str = "results"):
        self.json_directory = Path(json_directory)
        self.db_service = get_db_service()
        self.migration_stats = {
            'total_files': 0,
            'successful_migrations': 0,
            'failed_migrations': 0,
            'skipped_files': 0,
            'validation_errors': 0,
            'database_errors': 0,
            'start_time': None,
            'end_time': None,
            'errors': []
        }
    
    def discover_json_files(self) -> List[Path]:
        """Discover all JSON files in the results directory"""
        if not self.json_directory.exists():
            logger.warning(f"Results directory not found: {self.json_directory}")
            return []
        
        json_files = []
        
        # Look for JSON files in various patterns
        patterns = [
            "*.json",
            "**/*.json",
            "**/analysis_*.json",
            "**/user_*.json"
        ]
        
        for pattern in patterns:
            files = list(self.json_directory.glob(pattern))
            json_files.extend(files)
        
        # Remove duplicates
        json_files = list(set(json_files))
        
        logger.info(f"📁 Discovered {len(json_files)} JSON files")
        return json_files
    
    def load_json_file(self, file_path: Path) -> Tuple[bool, Dict[str, Any]]:
        """Load and validate JSON file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Basic validation
            if not isinstance(data, dict):
                logger.warning(f"⚠️ Invalid JSON structure in {file_path}: not a dictionary")
                return False, {}
            
            # Check for required fields
            if 'username' not in data and 'github_username' not in data:
                logger.warning(f"⚠️ Missing username in {file_path}")
                return False, {}
            
            return True, data
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON decode error in {file_path}: {str(e)}")
            return False, {}
        except Exception as e:
            logger.error(f"❌ Error loading {file_path}: {str(e)}")
            return False, {}
    
    def transform_json_data(self, json_data: Dict[str, Any]) -> Dict[str, Any]:
        """Transform JSON data to match database schema"""
        # Normalize username field
        if 'github_username' in json_data:
            json_data['username'] = json_data['github_username']
        elif 'username' not in json_data:
            raise ValueError("No username field found")
        
        # Ensure required fields have default values
        defaults = {
            'email': None,
            'overall_score': None,
            'activity_score': None,
            'primary_language': None,
            'total_stars': 0,
            'total_commits': 0,
            'total_lines': 0,
            'language_count': 0,
            'scan_completed': True,
            'profile_completed': False,
            'is_public': True
        }
        
        for key, default_value in defaults.items():
            if key not in json_data:
                json_data[key] = default_value
        
        # Transform nested structures
        if 'analysis_results' in json_data:
            # If data is wrapped in analysis_results, flatten it
            analysis_data = json_data['analysis_results']
            json_data.update(analysis_data)
        
        # Ensure JSONB structures exist
        if 'languages' not in json_data:
            json_data['languages'] = []
        
        if 'repositories' not in json_data:
            json_data['repositories'] = []
        
        # Convert string scores to float
        score_fields = ['overall_score', 'activity_score', 'acid_scoring', 'importance_score']
        for field in score_fields:
            if field in json_data and json_data[field] is not None:
                try:
                    json_data[field] = float(json_data[field])
                except (ValueError, TypeError):
                    logger.warning(f"⚠️ Invalid score value for {field}: {json_data[field]}")
                    json_data[field] = None
        
        # Convert string numbers to int
        int_fields = ['total_stars', 'total_commits', 'total_lines', 'language_count', 'graduation_year']
        for field in int_fields:
            if field in json_data and json_data[field] is not None:
                try:
                    json_data[field] = int(json_data[field])
                except (ValueError, TypeError):
                    logger.warning(f"⚠️ Invalid integer value for {field}: {json_data[field]}")
                    json_data[field] = 0 if field != 'graduation_year' else None
        
        return json_data
    
    def migrate_single_file(self, file_path: Path) -> bool:
        """Migrate a single JSON file to PostgreSQL"""
        try:
            # Load JSON data
            success, json_data = self.load_json_file(file_path)
            if not success:
                self.migration_stats['validation_errors'] += 1
                return False
            
            # Transform data
            transformed_data = self.transform_json_data(json_data)
            
            # Save to database
            success = self.db_service.save_user_to_db(transformed_data)
            
            if success:
                logger.debug(f"✅ Migrated {file_path.name} -> {transformed_data['username']}")
                return True
            else:
                logger.error(f"❌ Database save failed for {file_path.name}")
                self.migration_stats['database_errors'] += 1
                self.migration_stats['errors'].append({
                    'file': str(file_path),
                    'username': transformed_data.get('username', 'unknown'),
                    'error': 'Database save failed'
                })
                return False
                
        except Exception as e:
            logger.error(f"❌ Migration error for {file_path.name}: {str(e)}")
            self.migration_stats['errors'].append({
                'file': str(file_path),
                'error': str(e)
            })
            return False
    
    def validate_migration(self) -> Dict[str, Any]:
        """Validate migration results"""
        validation_results = {
            'database_user_count': 0,
            'sample_users_verified': 0,
            'jsonb_integrity_verified': 0,
            'validation_errors': []
        }
        
        try:
            # Get total user count
            stats = self.db_service.get_database_stats()
            validation_results['database_user_count'] = stats.get('total_users', 0)
            
            # Sample verification - check a few users
            with self.db_service.SessionLocal() as session:
                from database.models.user_profile import UserProfile
                
                sample_users = session.query(UserProfile).limit(10).all()
                
                for user in sample_users:
                    # Verify basic fields
                    if user.github_username and user.v3_analysis_data:
                        validation_results['sample_users_verified'] += 1
                        
                        # Verify JSONB structure
                        v3_data = user.v3_analysis_data
                        if isinstance(v3_data, dict) and ('languages' in v3_data or 'repositories' in v3_data):
                            validation_results['jsonb_integrity_verified'] += 1
            
        except Exception as e:
            validation_results['validation_errors'].append(str(e))
        
        return validation_results
    
    def generate_migration_report(self) -> str:
        """Generate comprehensive migration report"""
        duration = 0
        if self.migration_stats['start_time'] and self.migration_stats['end_time']:
            duration = self.migration_stats['end_time'] - self.migration_stats['start_time']
        
        report = f"""
📊 JSON to PostgreSQL Migration Report
{'='*50}

⏱️  Migration Duration: {duration:.1f} seconds
📁 Total Files Processed: {self.migration_stats['total_files']}

✅ Successful Migrations: {self.migration_stats['successful_migrations']}
❌ Failed Migrations: {self.migration_stats['failed_migrations']}
⏭️  Skipped Files: {self.migration_stats['skipped_files']}

🔍 Error Breakdown:
   - Validation Errors: {self.migration_stats['validation_errors']}
   - Database Errors: {self.migration_stats['database_errors']}

📈 Success Rate: {(self.migration_stats['successful_migrations'] / max(1, self.migration_stats['total_files'])) * 100:.1f}%

"""
        
        # Add validation results
        validation = self.validate_migration()
        report += f"""
🔍 Post-Migration Validation:
   - Database User Count: {validation['database_user_count']}
   - Sample Users Verified: {validation['sample_users_verified']}/10
   - JSONB Integrity Verified: {validation['jsonb_integrity_verified']}/10

"""
        
        # Add error details if any
        if self.migration_stats['errors']:
            report += "❌ Migration Errors:\n"
            for i, error in enumerate(self.migration_stats['errors'][:10], 1):  # Show first 10 errors
                report += f"   {i}. {error['file']}: {error['error']}\n"
            
            if len(self.migration_stats['errors']) > 10:
                report += f"   ... and {len(self.migration_stats['errors']) - 10} more errors\n"
        
        return report
    
    def migrate_all(self, dry_run: bool = False) -> bool:
        """Migrate all JSON files to PostgreSQL"""
        print("🚀 Starting JSON to PostgreSQL Migration")
        print("=" * 50)
        
        if dry_run:
            print("🔍 DRY RUN MODE - No data will be written to database")
        
        self.migration_stats['start_time'] = time.time()
        
        # Test database connection
        success, message = self.db_service.test_connection()
        if not success:
            print(f"❌ Database connection failed: {message}")
            return False
        
        print(f"✅ Connected to database: {message}")
        
        # Discover JSON files
        json_files = self.discover_json_files()
        if not json_files:
            print("⚠️ No JSON files found for migration")
            return True
        
        self.migration_stats['total_files'] = len(json_files)
        print(f"📁 Found {len(json_files)} JSON files to migrate")
        
        # Process files
        for i, file_path in enumerate(json_files, 1):
            if i % 50 == 0 or i == len(json_files):
                print(f"📊 Processing file {i}/{len(json_files)}: {file_path.name}")
            
            if dry_run:
                # In dry run, just validate the file
                success, data = self.load_json_file(file_path)
                if success:
                    try:
                        self.transform_json_data(data)
                        self.migration_stats['successful_migrations'] += 1
                    except Exception as e:
                        self.migration_stats['failed_migrations'] += 1
                        logger.debug(f"Dry run validation failed for {file_path.name}: {str(e)}")
                else:
                    self.migration_stats['failed_migrations'] += 1
            else:
                # Actual migration
                if self.migrate_single_file(file_path):
                    self.migration_stats['successful_migrations'] += 1
                else:
                    self.migration_stats['failed_migrations'] += 1
        
        self.migration_stats['end_time'] = time.time()
        
        # Generate and display report
        report = self.generate_migration_report()
        print(report)
        
        # Save report to file
        report_file = Path(f"migration_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        with open(report_file, 'w') as f:
            f.write(report)
        print(f"📄 Migration report saved to: {report_file}")
        
        # Determine success
        success_rate = self.migration_stats['successful_migrations'] / max(1, self.migration_stats['total_files'])
        
        if success_rate >= 0.9:
            print("🎉 Migration completed successfully!")
            return True
        elif success_rate >= 0.7:
            print("⚠️ Migration completed with some issues")
            return True
        else:
            print("❌ Migration failed - too many errors")
            return False

def main():
    """Main migration function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Migrate JSON files to PostgreSQL database')
    parser.add_argument('--json-dir', default='results', help='Directory containing JSON files')
    parser.add_argument('--dry-run', action='store_true', help='Validate files without writing to database')
    
    args = parser.parse_args()
    
    try:
        migrator = JSONToPostgreSQLMigrator(json_directory=args.json_dir)
        success = migrator.migrate_all(dry_run=args.dry_run)
        
        if success:
            print("\n✅ Migration process completed successfully!")
        else:
            print("\n❌ Migration process failed!")
        
        return success
        
    except KeyboardInterrupt:
        print("\n⏹️ Migration interrupted by user")
        return False
    except Exception as e:
        print(f"\n💥 Migration crashed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)