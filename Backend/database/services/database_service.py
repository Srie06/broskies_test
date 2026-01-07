"""
PostgreSQL Database Service Layer for BroskiesHub V3
Implements all CRUD operations, upsert logic, and query optimizations
Enhanced with comprehensive validation and error handling
Phase 6.1: Integrated with query performance monitoring
"""

import psycopg2
from sqlalchemy import create_engine, text, func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError, DataError
from typing import Dict, Any, Optional, List, Tuple
import logging
from datetime import datetime, date, time
import json
from decimal import Decimal

from database.config import SessionLocal, engine
from database.models.user_profile import UserProfile
from database.monitoring.query_monitor import setup_sqlalchemy_monitoring, get_query_monitor
from database.monitoring.performance_dashboard import get_performance_dashboard
from database.monitoring.connection_pool_monitor import setup_connection_pool_monitoring, get_connection_pool_monitor
from database.monitoring.pool_optimizer import get_pool_optimizer

logger = logging.getLogger(__name__)

class ValidationError(Exception):
    """Custom exception for data validation errors"""
    pass

class DatabaseService:
    def __init__(self, database_url: Optional[str] = None):
        if database_url:
            self.engine = create_engine(
                database_url,
                pool_size=20,
                max_overflow=30,
                pool_pre_ping=True,
                pool_recycle=3600,
                echo=False  # Set to True for SQL debugging
            )
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        else:
            self.engine = engine
            self.SessionLocal = SessionLocal
        
        # Phase 6.1: Set up query performance monitoring
        setup_sqlalchemy_monitoring(self.engine)
        self.query_monitor = get_query_monitor()
        self.performance_dashboard = get_performance_dashboard(self)
        
        # Phase 6.2: Set up connection pool monitoring
        self.pool_monitor = setup_connection_pool_monitoring(self.engine)
        self.pool_optimizer = get_pool_optimizer(self)
        
        logger.info("🔍 Database service initialized with performance and pool monitoring")
    
    def validate_analysis_data(self, analysis_results: Dict[str, Any]) -> None:
        """
        Comprehensive validation of V3 analysis data before storage
        Phase 3.4: Data validation and error handling
        """
        # Validate required fields
        if not analysis_results.get('username'):
            raise ValidationError("github_username is required")
        
        # Validate score ranges (0-100)
        score_fields = ['overall_score', 'activity_score', 'acid_scoring', 'importance_score']
        for field in score_fields:
            score = analysis_results.get(field)
            if score is not None:
                try:
                    score_val = float(score)
                    if not (0 <= score_val <= 100):
                        raise ValidationError(f"{field} must be between 0 and 100, got {score_val}")
                except (ValueError, TypeError):
                    raise ValidationError(f"{field} must be a valid number, got {score}")
        
        # Validate work_status enum
        work_status = analysis_results.get('work_status')
        if work_status and work_status not in ['ready_to_work', 'work_after_graduation', 'not_available']:
            raise ValidationError(f"Invalid work_status: {work_status}")
        
        # Validate importance_category enum
        importance_category = analysis_results.get('importance_category')
        if importance_category and importance_category not in ['flagship', 'significant', 'supporting']:
            raise ValidationError(f"Invalid importance_category: {importance_category}")
        
        # Validate JSONB structure
        self._validate_jsonb_structure(analysis_results)
        
        logger.debug(f"✅ Validation passed for user: {analysis_results.get('username')}")
    
    def _validate_jsonb_structure(self, analysis_results: Dict[str, Any]) -> None:
        """Validate JSONB structure for V3 analysis data"""
        try:
            # Create a copy without non-JSON serializable fields for validation
            json_testable = {}
            for key, value in analysis_results.items():
                # Skip fields that are expected to be non-JSON serializable
                if key in ['scan_date', 'scan_time', 'github_created_on', 'github_updated_on']:
                    continue
                json_testable[key] = value
            
            # Test JSON serialization
            json.dumps(json_testable)
        except (TypeError, ValueError) as e:
            raise ValidationError(f"Invalid JSON structure: {str(e)}")
        
        # Validate languages array structure
        languages = analysis_results.get('languages', [])
        if languages and isinstance(languages, list):
            for i, lang in enumerate(languages):
                if not isinstance(lang, dict):
                    raise ValidationError(f"Language {i} must be an object")
                if 'name' not in lang:
                    raise ValidationError(f"Language {i} missing required 'name' field")
        
        # Validate repositories array structure
        repositories = analysis_results.get('repositories', [])
        if repositories and isinstance(repositories, list):
            for i, repo in enumerate(repositories):
                if not isinstance(repo, dict):
                    raise ValidationError(f"Repository {i} must be an object")
                if 'name' not in repo:
                    raise ValidationError(f"Repository {i} missing required 'name' field")
    
    def save_user_to_db(self, analysis_results: Dict[str, Any]) -> bool:
        """
        Enhanced Schema-First UPSERT with comprehensive validation
        Phase 3.1: Complete implementation with profile preservation
        """
        try:
            # Phase 3.4: Validate data before processing
            self.validate_analysis_data(analysis_results)
            
            with self.SessionLocal() as session:
                github_username = analysis_results.get('username')
                
                # Extract all 40+ fields from V3 analysis
                upsert_data = {
                    'github_username': github_username,
                    'email': analysis_results.get('email'),
                    'profile_pic': analysis_results.get('profile_pic'),
                    'company': analysis_results.get('company'),
                    'bio': analysis_results.get('bio'),
                    'description': analysis_results.get('description'),
                    'links': analysis_results.get('links'),
                    
                    # Profile completion fields (may be None for scan-only data)
                    'full_name': analysis_results.get('full_name'),
                    'university': analysis_results.get('university'),
                    'district': analysis_results.get('district'),
                    'work_status': analysis_results.get('work_status'),
                    'graduation_year': analysis_results.get('graduation_year'),
                    'mobile_number_encrypted': analysis_results.get('mobile_number_encrypted'),
                    'profile_completed': analysis_results.get('profile_completed', False),
                    
                    # GitHub profile data
                    'github_created_on': self._parse_datetime(analysis_results.get('github_created_on')),
                    'github_updated_on': self._parse_datetime(analysis_results.get('github_updated_on')),
                    'longest_streak': analysis_results.get('longest_streak', 0),
                    
                    # Repository statistics
                    'repos_fetched': analysis_results.get('repos_fetched', 0),
                    'displayed_repos': analysis_results.get('displayed_repos', 0),
                    'repo_count': analysis_results.get('repo_count', 0),
                    'repo_evaluated': analysis_results.get('repo_evaluated', 0),
                    
                    # Scoring data
                    'overall_score': analysis_results.get('overall_score'),
                    'activity_score': analysis_results.get('activity_score'),
                    'acid_scoring': analysis_results.get('acid_scoring'),
                    'importance_score': analysis_results.get('importance_score'),
                    'importance_category': analysis_results.get('importance_category'),
                    
                    # Code metrics (extracted for fast queries)
                    'total_stars': analysis_results.get('total_stars', 0),
                    'total_forks': analysis_results.get('total_forks', 0),
                    'total_commits': analysis_results.get('total_commits', 0),
                    'total_lines': analysis_results.get('total_lines', 0),
                    'total_files': analysis_results.get('total_files', 0),
                    
                    # Language analysis
                    'language_count': analysis_results.get('language_count', 0),
                    'primary_language': analysis_results.get('primary_language'),
                    
                    # Temporal data
                    'scan_date': date.today(),
                    'scan_time': datetime.now().time(),
                    
                    # Social metrics
                    'followers': analysis_results.get('followers', 0),
                    'following': analysis_results.get('following', 0),
                    'public_repos': analysis_results.get('public_repos', 0),
                    
                    # Master JSONB column - Complete V3 analysis data
                    'v3_analysis_data': analysis_results,
                    
                    # System fields
                    'scan_completed': True,
                    'updated_at': datetime.utcnow()
                }
                
                # PostgreSQL UPSERT with profile preservation using func.coalesce
                stmt = insert(UserProfile).values(**upsert_data)
                
                # On conflict, update everything except preserved fields
                update_dict = {key: stmt.excluded[key] for key in upsert_data.keys() 
                              if key not in ['github_username', 'created_at']}
                
                # Preserve profile completion fields if they exist (Phase 3.1)
                update_dict['full_name'] = func.coalesce(UserProfile.full_name, stmt.excluded.full_name)
                update_dict['university'] = func.coalesce(UserProfile.university, stmt.excluded.university)
                update_dict['district'] = func.coalesce(UserProfile.district, stmt.excluded.district)
                update_dict['work_status'] = func.coalesce(UserProfile.work_status, stmt.excluded.work_status)
                update_dict['graduation_year'] = func.coalesce(UserProfile.graduation_year, stmt.excluded.graduation_year)
                update_dict['mobile_number_encrypted'] = func.coalesce(UserProfile.mobile_number_encrypted, stmt.excluded.mobile_number_encrypted)
                update_dict['profile_completed'] = func.coalesce(UserProfile.profile_completed, stmt.excluded.profile_completed)
                
                # Preserve v3_analysis_data if it exists (don't overwrite with empty data)
                update_dict['v3_analysis_data'] = func.coalesce(UserProfile.v3_analysis_data, stmt.excluded.v3_analysis_data)
                
                stmt = stmt.on_conflict_do_update(
                    index_elements=['github_username'],
                    set_=update_dict
                )
                
                # Execute with atomic transaction
                session.execute(stmt)
                session.commit()
                
                logger.info(f"✅ Successfully saved/updated user: {github_username}")
                return True
                
        except ValidationError as e:
            logger.error(f"❌ Validation error for user {analysis_results.get('username', 'unknown')}: {str(e)}")
            return False
        except IntegrityError as e:
            logger.error(f"❌ Database integrity error: {str(e)}")
            return False
        except DataError as e:
            logger.error(f"❌ Database data error: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"❌ Unexpected error saving user to database: {str(e)}")
            return False
    
    def update_profile_completion(self, github_username: str, profile_data: Dict[str, Any]) -> bool:
        """
        Enhanced targeted UPDATE for profile completion
        Phase 3.3: Secure profile updates with validation
        """
        try:
            # Validate profile data
            self._validate_profile_data(profile_data)
            
            with self.SessionLocal() as session:
                user = session.query(UserProfile).filter(
                    UserProfile.github_username == github_username
                ).first()
                
                if not user:
                    logger.warning(f"User not found for profile completion: {github_username}")
                    return False
                
                # Update profile completion fields only (Phase 3.3)
                updated_fields = []
                
                if 'full_name' in profile_data:
                    user.full_name = profile_data['full_name']
                    updated_fields.append('full_name')
                
                if 'university' in profile_data:
                    user.university = profile_data['university']
                    updated_fields.append('university')
                
                if 'district' in profile_data:
                    user.district = profile_data['district']
                    updated_fields.append('district')
                
                if 'work_status' in profile_data:
                    # Validate work_status
                    if profile_data['work_status'] not in ['ready_to_work', 'work_after_graduation', 'not_available']:
                        raise ValidationError(f"Invalid work_status: {profile_data['work_status']}")
                    user.work_status = profile_data['work_status']
                    updated_fields.append('work_status')
                
                if 'graduation_year' in profile_data:
                    year = profile_data['graduation_year']
                    if year and (year < 1950 or year > 2030):
                        raise ValidationError(f"Invalid graduation_year: {year}")
                    user.graduation_year = year
                    updated_fields.append('graduation_year')
                
                if 'mobile_number' in profile_data:
                    user.encrypt_mobile_number(profile_data['mobile_number'])
                    updated_fields.append('mobile_number')
                
                if 'bio' in profile_data:
                    user.bio = profile_data['bio']
                    updated_fields.append('bio')
                
                if 'company' in profile_data:
                    user.company = profile_data['company']
                    updated_fields.append('company')
                
                if 'links' in profile_data:
                    user.links = profile_data['links']
                    updated_fields.append('links')
                
                # Auto-set profile_completed=True when key fields present
                if user.full_name and user.university and user.district and user.bio and user.company:
                    user.profile_completed = True
                    updated_fields.append('profile_completed')
                
                # Update timestamp
                user.updated_at = datetime.utcnow()
                
                session.commit()
                
                logger.info(f"✅ Profile updated for {github_username}: {', '.join(updated_fields)}")
                return True
                
        except ValidationError as e:
            logger.error(f"❌ Profile validation error for {github_username}: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"❌ Error updating profile completion for {github_username}: {str(e)}")
            return False
    
    def _validate_profile_data(self, profile_data: Dict[str, Any]) -> None:
        """Validate profile completion data"""
        # Validate work_status if provided
        work_status = profile_data.get('work_status')
        if work_status and work_status not in ['ready_to_work', 'work_after_graduation', 'not_available']:
            raise ValidationError(f"Invalid work_status: {work_status}")
        
        # Validate graduation_year if provided
        graduation_year = profile_data.get('graduation_year')
        if graduation_year:
            try:
                year = int(graduation_year)
                if year < 1950 or year > 2030:
                    raise ValidationError(f"graduation_year must be between 1950 and 2030, got {year}")
            except (ValueError, TypeError):
                raise ValidationError(f"graduation_year must be a valid integer, got {graduation_year}")
        
        # Validate links if provided
        links = profile_data.get('links')
        if links and not isinstance(links, dict):
            raise ValidationError("links must be a JSON object")
    
    def get_user_profile(self, github_username: str, include_sensitive: bool = False) -> Optional[Dict[str, Any]]:
        """Instant profile loading for recruiters - Single query retrieval"""
        try:
            with self.SessionLocal() as session:
                user = session.query(UserProfile).filter(
                    UserProfile.github_username == github_username
                ).first()
                
                if user:
                    return user.to_dict(include_sensitive=include_sensitive)
                return None
                
        except Exception as e:
            logger.error(f"❌ Error fetching user profile for {github_username}: {str(e)}")
            return None
    
    def get_user_rankings(self, github_username: str) -> Optional[Dict[str, Any]]:
        """
        Get real-time rankings using PostgreSQL window functions
        Phase 4.3: Call get_user_rankings() PostgreSQL function
        """
        try:
            with self.SessionLocal() as session:
                result = session.execute(
                    text("SELECT * FROM get_user_rankings(:username)"),
                    {"username": github_username}
                ).fetchone()
                
                if result:
                    return {
                        'github_username': result.github_username,
                        'full_name': result.full_name,
                        'university': result.university,
                        'district': result.district,
                        'overall_score': float(result.overall_score) if result.overall_score else None,
                        'primary_language': result.primary_language,
                        'work_status': result.work_status,
                        
                        # Global rankings
                        'global_rank': result.global_rank,
                        'global_percentile': float(result.global_percentile) if result.global_percentile else None,
                        'total_global_users': result.total_global_users,
                        
                        # University rankings
                        'university_rank': result.university_rank,
                        'university_percentile': float(result.university_percentile) if result.university_percentile else None,
                        'total_university_users': result.total_university_users,
                        
                        # District rankings
                        'district_rank': result.district_rank,
                        'district_percentile': float(result.district_percentile) if result.district_percentile else None,
                        'total_district_users': result.total_district_users,
                        
                        # Language rankings
                        'language_rank': result.language_rank,
                        'language_percentile': float(result.language_percentile) if result.language_percentile else None,
                        'total_language_users': result.total_language_users,
                        
                        # Work status rankings
                        'work_status_rank': result.work_status_rank,
                        'work_status_percentile': float(result.work_status_percentile) if result.work_status_percentile else None,
                        'total_work_status_users': result.total_work_status_users,
                        
                        # Additional context
                        'graduation_year_rank': result.graduation_year_rank,
                        'total_stars': result.total_stars,
                        'total_commits': result.total_commits,
                        'profile_completed': result.profile_completed,
                        'is_public': result.is_public
                    }
                return None
                
        except Exception as e:
            logger.error(f"❌ Error fetching user rankings for {github_username}: {str(e)}")
            return None
    
    def search_recruiter_candidates(
        self, 
        university: Optional[str] = None,
        district: Optional[str] = None,
        work_status: Optional[str] = None,
        primary_language: Optional[str] = None,
        min_score: float = 0,
        graduation_year: Optional[int] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        Optimized recruiter search with filtering
        Phase 4.4: Call get_recruiter_candidates() PostgreSQL function
        """
        try:
            with self.SessionLocal() as session:
                results = session.execute(
                    text("SELECT * FROM get_recruiter_candidates(:university, :district, :work_status, :primary_language, :min_score, :graduation_year, :limit, :offset)"),
                    {
                        "university": university,
                        "district": district,
                        "work_status": work_status,
                        "primary_language": primary_language,
                        "min_score": min_score,
                        "graduation_year": graduation_year,
                        "limit": limit,
                        "offset": offset
                    }
                ).fetchall()
                
                candidates = []
                for result in results:
                    candidates.append({
                        'github_username': result.github_username,
                        'full_name': result.full_name,
                        'university': result.university,
                        'district': result.district,
                        'overall_score': float(result.overall_score) if result.overall_score else None,
                        'activity_score': float(result.activity_score) if result.activity_score else None,
                        'primary_language': result.primary_language,
                        'work_status': result.work_status,
                        'graduation_year': result.graduation_year,
                        'total_stars': result.total_stars,
                        'total_commits': result.total_commits,
                        'total_lines': result.total_lines,
                        'language_count': result.language_count,
                        
                        # Rankings
                        'global_rank': result.global_rank,
                        'global_percentile': float(result.global_percentile) if result.global_percentile else None,
                        'university_rank': result.university_rank,
                        'university_percentile': float(result.university_percentile) if result.university_percentile else None,
                        'district_rank': result.district_rank,
                        'district_percentile': float(result.district_percentile) if result.district_percentile else None,
                        'language_rank': result.language_rank,
                        'work_status_rank': result.work_status_rank,
                        
                        # Contact info
                        'profile_pic': result.profile_pic,
                        'mobile_number_encrypted': result.mobile_number_encrypted,
                        
                        # Status
                        'profile_completed': result.profile_completed,
                        'scan_completed': result.scan_completed,
                        'created_at': result.created_at.isoformat() if result.created_at else None,
                        'updated_at': result.updated_at.isoformat() if result.updated_at else None
                    })
                
                return candidates
                
        except Exception as e:
            logger.error(f"❌ Error searching recruiter candidates: {str(e)}")
            return []
    
    def get_leaderboard(
        self, 
        scope: str = 'global',  # 'global', 'university', 'district', 'language'
        scope_value: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        Get leaderboard using dynamic ranking views
        Phase 4: Dynamic leaderboard generation
        """
        try:
            with self.SessionLocal() as session:
                results = session.execute(
                    text("SELECT * FROM get_leaderboard(:scope, :scope_value, :limit, :offset)"),
                    {
                        "scope": scope,
                        "scope_value": scope_value,
                        "limit": limit,
                        "offset": offset
                    }
                ).fetchall()
                
                leaderboard = []
                for result in results:
                    entry = {
                        'github_username': result.github_username,
                        'full_name': result.full_name,
                        'university': result.university,
                        'district': result.district,
                        'overall_score': float(result.overall_score) if result.overall_score else None,
                        'primary_language': result.primary_language,
                        'work_status': result.work_status,
                        'total_stars': result.total_stars,
                        'total_commits': result.total_commits,
                        'rank': result.rank_position,
                        'percentile': float(result.percentile_position) if result.percentile_position else None,
                        'profile_pic': result.profile_pic
                    }
                    leaderboard.append(entry)
                
                return leaderboard
                
        except Exception as e:
            logger.error(f"❌ Error fetching leaderboard: {str(e)}")
            return []
    
    def get_ranking_performance_stats(self) -> Dict[str, Any]:
        """Get ranking system performance statistics"""
        try:
            with self.SessionLocal() as session:
                # Test query performance for different ranking views
                import time
                
                stats = {}
                
                # Test global rankings performance
                start_time = time.time()
                session.execute(text("SELECT COUNT(*) FROM global_rankings")).fetchone()
                global_time = (time.time() - start_time) * 1000
                
                # Test comprehensive rankings performance
                start_time = time.time()
                session.execute(text("SELECT COUNT(*) FROM comprehensive_rankings")).fetchone()
                comprehensive_time = (time.time() - start_time) * 1000
                
                # Test user ranking function performance
                start_time = time.time()
                session.execute(text("SELECT * FROM get_user_rankings('test_user') LIMIT 1")).fetchall()
                user_ranking_time = (time.time() - start_time) * 1000
                
                stats = {
                    'global_rankings_query_time_ms': round(global_time, 2),
                    'comprehensive_rankings_query_time_ms': round(comprehensive_time, 2),
                    'user_ranking_function_time_ms': round(user_ranking_time, 2),
                    'performance_target_ms': 100,
                    'meets_performance_target': all([
                        global_time < 100,
                        comprehensive_time < 100,
                        user_ranking_time < 100
                    ])
                }
                
                return stats
                
        except Exception as e:
            logger.error(f"❌ Error getting ranking performance stats: {str(e)}")
            return {}
        """Get database statistics for monitoring"""
        try:
            with self.SessionLocal() as session:
                stats = {}
                
                # Total users
                stats['total_users'] = session.query(UserProfile).count()
                
                # Completed profiles
                stats['completed_profiles'] = session.query(UserProfile).filter(
                    UserProfile.profile_completed == True
                ).count()
                
                # Completed scans
                stats['completed_scans'] = session.query(UserProfile).filter(
                    UserProfile.scan_completed == True
                ).count()
                
                # Public profiles
                stats['public_profiles'] = session.query(UserProfile).filter(
                    UserProfile.is_public == True
                ).count()
                
                # University distribution
                university_stats = session.execute(text("""
                    SELECT university, COUNT(*) as count
                    FROM user_profiles 
                    WHERE university IS NOT NULL AND scan_completed = TRUE
                    GROUP BY university 
                    ORDER BY count DESC 
                    LIMIT 10
                """)).fetchall()
                
                stats['top_universities'] = [
                    {'university': row.university, 'count': row.count}
                    for row in university_stats
                ]
                
                # Language distribution
                language_stats = session.execute(text("""
                    SELECT primary_language, COUNT(*) as count
                    FROM user_profiles 
                    WHERE primary_language IS NOT NULL AND scan_completed = TRUE
                    GROUP BY primary_language 
                    ORDER BY count DESC 
                    LIMIT 10
                """)).fetchall()
                
                stats['top_languages'] = [
                    {'language': row.primary_language, 'count': row.count}
                    for row in language_stats
                ]
                
                return stats
                
        except Exception as e:
            logger.error(f"❌ Error fetching database stats: {str(e)}")
            return {}
                
        except Exception as e:
            logger.error(f"❌ Error fetching database stats: {str(e)}")
            return {}
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics for monitoring"""
        try:
            with self.SessionLocal() as session:
                stats = {}
                
                # Total users
                stats['total_users'] = session.query(UserProfile).count()
                
                # Completed profiles
                stats['completed_profiles'] = session.query(UserProfile).filter(
                    UserProfile.profile_completed == True
                ).count()
                
                # Completed scans
                stats['completed_scans'] = session.query(UserProfile).filter(
                    UserProfile.scan_completed == True
                ).count()
                
                # Public profiles
                stats['public_profiles'] = session.query(UserProfile).filter(
                    UserProfile.is_public == True
                ).count()
                
                # University distribution
                university_stats = session.execute(text("""
                    SELECT university, COUNT(*) as count
                    FROM user_profiles 
                    WHERE university IS NOT NULL AND scan_completed = TRUE
                    GROUP BY university 
                    ORDER BY count DESC 
                    LIMIT 10
                """)).fetchall()
                
                stats['top_universities'] = [
                    {'university': row.university, 'count': row.count}
                    for row in university_stats
                ]
                
                # Language distribution
                language_stats = session.execute(text("""
                    SELECT primary_language, COUNT(*) as count
                    FROM user_profiles 
                    WHERE primary_language IS NOT NULL AND scan_completed = TRUE
                    GROUP BY primary_language 
                    ORDER BY count DESC 
                    LIMIT 10
                """)).fetchall()
                
                stats['top_languages'] = [
                    {'language': row.primary_language, 'count': row.count}
                    for row in language_stats
                ]
                
                return stats
                
        except Exception as e:
            logger.error(f"❌ Error fetching database stats: {str(e)}")
            return {}

    def _parse_datetime(self, dt_string: Optional[str]) -> Optional[datetime]:
        """Parse datetime string to datetime object"""
        if not dt_string:
            return None
        
        try:
            # Handle various datetime formats
            if 'T' in dt_string:
                if dt_string.endswith('Z'):
                    return datetime.fromisoformat(dt_string.replace('Z', '+00:00'))
                else:
                    return datetime.fromisoformat(dt_string)
            else:
                return datetime.fromisoformat(dt_string)
        except Exception:
            return None
    
    def test_connection(self) -> Tuple[bool, str]:
        """Test database connection"""
        try:
            with self.SessionLocal() as session:
                result = session.execute(text("SELECT version()"))
                version = result.fetchone()[0]
                return True, version
        except Exception as e:
            return False, str(e)
    
    def create_tables(self) -> bool:
        """Create all database tables"""
        try:
            from database.models.user_profile import UserProfile
            UserProfile.metadata.create_all(bind=self.engine)
            logger.info("✅ Database tables created successfully")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to create tables: {str(e)}")
            return False
    
    # Phase 6.1: Performance Monitoring Methods
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get comprehensive performance metrics"""
        return self.performance_dashboard.get_dashboard_overview()
    
    def get_query_performance(self) -> Dict[str, Any]:
        """Get detailed query performance metrics"""
        return self.performance_dashboard.get_query_performance_metrics()
    
    def get_slow_queries(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent slow queries"""
        return self.query_monitor.get_slow_queries(limit)
    
    def get_query_statistics(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get aggregated query statistics"""
        return self.query_monitor.get_query_stats(limit)
    
    def get_optimization_recommendations(self) -> Dict[str, Any]:
        """Get query optimization recommendations"""
        return self.performance_dashboard.get_optimization_recommendations()
    
    def get_real_time_metrics(self) -> Dict[str, Any]:
        """Get real-time performance metrics"""
        return self.performance_dashboard.get_real_time_metrics()
    
    def reset_performance_stats(self):
        """Reset performance statistics"""
        self.query_monitor.reset_stats()
        logger.info("📊 Performance statistics reset")
    
    def export_performance_metrics(self, filepath: str):
        """Export performance metrics to file"""
        self.query_monitor.export_metrics(filepath)
        logger.info(f"📁 Performance metrics exported to {filepath}")
    
    # Phase 6.2: Connection Pool Monitoring Methods
    
    def get_connection_pool_status(self) -> Dict[str, Any]:
        """Get current connection pool status"""
        if self.pool_monitor:
            return self.pool_monitor.get_pool_status()
        return {'error': 'Pool monitor not available'}
    
    def get_connection_pool_statistics(self) -> Dict[str, Any]:
        """Get comprehensive connection pool statistics"""
        if self.pool_monitor:
            return self.pool_monitor.get_pool_statistics()
        return {'error': 'Pool monitor not available'}
    
    def get_connection_pool_health(self) -> Dict[str, Any]:
        """Get connection pool health analysis"""
        if self.pool_monitor:
            health = self.pool_monitor.get_pool_health()
            return {
                'pool_utilization': health.pool_utilization,
                'avg_checkout_time': health.avg_checkout_time,
                'avg_connection_lifetime': health.avg_connection_lifetime,
                'connection_failures': health.connection_failures,
                'pool_exhaustion_events': health.pool_exhaustion_events,
                'leak_detection_count': health.leak_detection_count,
                'health_score': health.health_score,
                'status': health.status,
                'recommendations': health.recommendations
            }
        return {'error': 'Pool monitor not available'}
    
    def detect_connection_leaks(self) -> List[Dict[str, Any]]:
        """Detect potential connection leaks"""
        if self.pool_monitor:
            return self.pool_monitor.detect_connection_leaks()
        return []
    
    def get_pool_optimization_recommendations(self) -> Dict[str, Any]:
        """Get connection pool optimization recommendations"""
        if self.pool_monitor:
            return self.pool_monitor.get_optimization_recommendations()
        return {'error': 'Pool monitor not available'}
    
    def run_connection_pool_load_test(self, concurrent_connections: int = 20, duration: int = 30) -> Dict[str, Any]:
        """Run connection pool load test"""
        if self.pool_optimizer:
            result = self.pool_optimizer.run_load_test(concurrent_connections, duration)
            return {
                'concurrent_connections': result.concurrent_connections,
                'test_duration': result.test_duration,
                'successful_operations': result.successful_operations,
                'failed_operations': result.failed_operations,
                'avg_response_time': result.avg_response_time,
                'max_response_time': result.max_response_time,
                'error_rate': result.error_rate,
                'throughput': result.throughput,
                'performance_score': result.get_score()
            }
        return {'error': 'Pool optimizer not available'}
    
    def analyze_pool_performance(self) -> Dict[str, Any]:
        """Analyze current pool performance and identify issues"""
        if self.pool_optimizer:
            return self.pool_optimizer.analyze_current_performance()
        return {'error': 'Pool optimizer not available'}
    
    def find_optimal_pool_configuration(self) -> Dict[str, Any]:
        """Find optimal pool configuration through testing"""
        if self.pool_optimizer:
            return self.pool_optimizer.find_optimal_pool_size()
        return {'error': 'Pool optimizer not available'}
    
    def simulate_pool_configuration(self, pool_size: int, max_overflow: int) -> Dict[str, Any]:
        """Simulate performance with different pool configuration"""
        if self.pool_optimizer:
            return self.pool_optimizer.simulate_configuration(pool_size, max_overflow)
        return {'error': 'Pool optimizer not available'}
    
    def export_pool_metrics(self, filepath: str):
        """Export connection pool metrics to file"""
        if self.pool_monitor:
            self.pool_monitor.export_metrics(filepath)
            logger.info(f"📁 Connection pool metrics exported to {filepath}")
        else:
            logger.error("❌ Pool monitor not available for export")
    
    def reset_pool_statistics(self):
        """Reset connection pool statistics"""
        if self.pool_monitor:
            self.pool_monitor.reset_statistics()
            logger.info("📊 Connection pool statistics reset")
        else:
            logger.error("❌ Pool monitor not available for reset")
    
    # Phase 6.3: Database Maintenance Methods
    
    def get_maintenance_manager(self):
        """Get the maintenance manager instance"""
        from database.maintenance.database_maintenance import get_maintenance_manager
        return get_maintenance_manager(self)
    
    def get_maintenance_scheduler(self, config=None):
        """Get the maintenance scheduler instance"""
        from database.maintenance.maintenance_scheduler import get_maintenance_scheduler
        return get_maintenance_scheduler(self, config)
    
    def run_maintenance_vacuum(self, table_name: str = "user_profiles", full_vacuum: bool = False) -> Dict[str, Any]:
        """Run VACUUM ANALYZE maintenance operation"""
        maintenance_manager = self.get_maintenance_manager()
        return maintenance_manager.run_vacuum_analyze(table_name, full_vacuum)
    
    def run_maintenance_reindex(self, index_name: Optional[str] = None, table_name: str = "user_profiles") -> Dict[str, Any]:
        """Run REINDEX maintenance operation"""
        maintenance_manager = self.get_maintenance_manager()
        return maintenance_manager.run_reindex(index_name, table_name)
    
    def update_maintenance_statistics(self, table_name: str = "user_profiles") -> Dict[str, Any]:
        """Update table statistics"""
        maintenance_manager = self.get_maintenance_manager()
        return maintenance_manager.update_table_statistics(table_name)
    
    def check_maintenance_bloat(self, table_name: str = "user_profiles") -> Dict[str, Any]:
        """Check table bloat status"""
        maintenance_manager = self.get_maintenance_manager()
        return maintenance_manager.check_table_bloat(table_name)
    
    def cleanup_maintenance_audit_logs(self, retention_days: int = 90) -> Dict[str, Any]:
        """Clean up old audit logs"""
        maintenance_manager = self.get_maintenance_manager()
        return maintenance_manager.cleanup_old_audit_logs(retention_days)
    
    def run_full_maintenance(self, include_reindex: bool = False) -> Dict[str, Any]:
        """Run complete maintenance routine"""
        maintenance_manager = self.get_maintenance_manager()
        return maintenance_manager.run_full_maintenance(include_reindex)
    
    def get_maintenance_recommendations(self) -> Dict[str, Any]:
        """Get maintenance schedule recommendations"""
        maintenance_manager = self.get_maintenance_manager()
        return maintenance_manager.get_maintenance_schedule_recommendations()
    
    def get_maintenance_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get maintenance operation history"""
        maintenance_manager = self.get_maintenance_manager()
        return maintenance_manager.get_maintenance_history(limit)
    
    def start_maintenance_scheduler(self, config=None):
        """Start the automated maintenance scheduler"""
        scheduler = self.get_maintenance_scheduler(config)
        scheduler.start_scheduler()
        logger.info("⏰ Maintenance scheduler started")
    
    def stop_maintenance_scheduler(self):
        """Stop the automated maintenance scheduler"""
        scheduler = self.get_maintenance_scheduler()
        scheduler.stop_scheduler()
        logger.info("⏰ Maintenance scheduler stopped")
    
    def get_maintenance_scheduler_status(self) -> Dict[str, Any]:
        """Get maintenance scheduler status"""
        scheduler = self.get_maintenance_scheduler()
        return scheduler.get_scheduler_status()
    
    def trigger_maintenance_operation(self, operation: str) -> Dict[str, Any]:
        """Manually trigger a maintenance operation"""
        scheduler = self.get_maintenance_scheduler()
        return scheduler.trigger_maintenance_now(operation)

    # Repository Analysis Methods
    def save_repository_analysis(self, repository_data: Dict[str, Any]) -> bool:
        """
        Save or update repository analysis data
        
        Args:
            repository_data: Dictionary containing repository analysis data
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            from database.models.repository_analysis import RepositoryAnalysis
            
            with self.SessionLocal() as session:
                # Check if repository analysis already exists
                existing = session.query(RepositoryAnalysis).filter(
                    RepositoryAnalysis.repository_name == repository_data.get('repository_name'),
                    RepositoryAnalysis.github_username == repository_data.get('github_username')
                ).first()
                
                if existing:
                    # Update existing record
                    for key, value in repository_data.items():
                        if hasattr(existing, key):
                            setattr(existing, key, value)
                    existing.analyzed_at = datetime.utcnow()
                    logger.info(f"✅ Updated repository analysis: {repository_data.get('repository_name')}")
                else:
                    # Create new record
                    repository_analysis = RepositoryAnalysis(**repository_data)
                    session.add(repository_analysis)
                    logger.info(f"✅ Created new repository analysis: {repository_data.get('repository_name')}")
                
                session.commit()
                return True
                
        except Exception as e:
            logger.error(f"❌ Error saving repository analysis: {str(e)}")
            return False
    
    def get_user_repositories(self, username: str, limit: int = 50, offset: int = 0, 
                            sort_by: str = "overall_score", sort_order: str = "desc",
                            filters: Optional[Dict] = None) -> List:
        """
        Get all repository analyses for a user with pagination and filtering
        
        Args:
            username: GitHub username
            limit: Number of records to return
            offset: Number of records to skip
            sort_by: Field to sort by
            sort_order: Sort order (asc/desc)
            filters: Additional filters
            
        Returns:
            List of RepositoryAnalysis objects
        """
        try:
            from database.models.repository_analysis import RepositoryAnalysis
            
            with self.SessionLocal() as session:
                query = session.query(RepositoryAnalysis).filter(
                    RepositoryAnalysis.github_username == username
                )
                
                # Apply filters
                if filters:
                    if 'primary_language' in filters:
                        query = query.filter(RepositoryAnalysis.primary_language == filters['primary_language'])
                    if 'min_overall_score' in filters:
                        query = query.filter(RepositoryAnalysis.overall_score >= filters['min_overall_score'])
                
                # Apply sorting
                if sort_order.lower() == 'desc':
                    query = query.order_by(getattr(RepositoryAnalysis, sort_by).desc())
                else:
                    query = query.order_by(getattr(RepositoryAnalysis, sort_by).asc())
                
                # Apply pagination
                repositories = query.offset(offset).limit(limit).all()
                
                logger.info(f"✅ Retrieved {len(repositories)} repositories for {username}")
                return repositories
                
        except Exception as e:
            logger.error(f"❌ Error retrieving repositories for {username}: {str(e)}")
            return []
    
    def get_user_repositories_count(self, username: str, filters: Optional[Dict] = None) -> int:
        """
        Get total count of repositories for a user
        
        Args:
            username: GitHub username
            filters: Additional filters
            
        Returns:
            Total count of repositories
        """
        try:
            from database.models.repository_analysis import RepositoryAnalysis
            
            with self.SessionLocal() as session:
                query = session.query(RepositoryAnalysis).filter(
                    RepositoryAnalysis.github_username == username
                )
                
                # Apply filters
                if filters:
                    if 'primary_language' in filters:
                        query = query.filter(RepositoryAnalysis.primary_language == filters['primary_language'])
                    if 'min_overall_score' in filters:
                        query = query.filter(RepositoryAnalysis.overall_score >= filters['min_overall_score'])
                
                count = query.count()
                return count
                
        except Exception as e:
            logger.error(f"❌ Error counting repositories for {username}: {str(e)}")
            return 0
    
    def get_repository_analysis(self, username: str, repository_slug: str):
        """
        Get detailed analysis for a specific repository
        
        Args:
            username: GitHub username
            repository_slug: Repository name
            
        Returns:
            RepositoryAnalysis object or None
        """
        try:
            from database.models.repository_analysis import RepositoryAnalysis
            
            with self.SessionLocal() as session:
                repository = session.query(RepositoryAnalysis).filter(
                    RepositoryAnalysis.github_username == username,
                    RepositoryAnalysis.repository_slug == repository_slug
                ).first()
                
                if repository:
                    logger.info(f"✅ Retrieved repository analysis: {username}/{repository_slug}")
                else:
                    logger.warning(f"⚠️ Repository analysis not found: {username}/{repository_slug}")
                
                return repository
                
        except Exception as e:
            logger.error(f"❌ Error retrieving repository analysis for {username}/{repository_slug}: {str(e)}")
            return None
    
    def get_user_repository_stats(self, username: str) -> Optional[Dict]:
        """
        Get aggregated repository statistics for a user
        
        Args:
            username: GitHub username
            
        Returns:
            Dictionary with aggregated statistics
        """
        try:
            from database.models.repository_analysis import RepositoryAnalysis
            
            with self.SessionLocal() as session:
                # Get basic statistics
                stats_query = session.query(
                    func.count(RepositoryAnalysis.id).label('total_repositories'),
                    func.avg(RepositoryAnalysis.overall_score).label('avg_overall_score'),
                    func.avg(RepositoryAnalysis.quality_score).label('avg_quality_score'),
                    func.avg(RepositoryAnalysis.activity_score).label('avg_activity_score'),
                    func.avg(RepositoryAnalysis.authenticity_score).label('avg_authenticity_score'),
                    func.sum(RepositoryAnalysis.files_analyzed).label('total_files_analyzed'),
                    func.max(RepositoryAnalysis.analyzed_at).label('last_analysis_date')
                ).filter(RepositoryAnalysis.github_username == username).first()
                
                if not stats_query or stats_query.total_repositories == 0:
                    return None
                
                # Get top repository
                top_repo = session.query(RepositoryAnalysis).filter(
                    RepositoryAnalysis.github_username == username
                ).order_by(RepositoryAnalysis.overall_score.desc()).first()
                
                # Get language distribution
                languages = session.query(
                    RepositoryAnalysis.primary_language,
                    func.count(RepositoryAnalysis.id).label('count')
                ).filter(
                    RepositoryAnalysis.github_username == username,
                    RepositoryAnalysis.primary_language.isnot(None)
                ).group_by(RepositoryAnalysis.primary_language).all()
                
                stats = {
                    'total_repositories': stats_query.total_repositories,
                    'avg_overall_score': float(stats_query.avg_overall_score or 0),
                    'avg_quality_score': float(stats_query.avg_quality_score or 0),
                    'avg_activity_score': float(stats_query.avg_activity_score or 0),
                    'avg_authenticity_score': float(stats_query.avg_authenticity_score or 0),
                    'total_files_analyzed': stats_query.total_files_analyzed or 0,
                    'last_analysis_date': stats_query.last_analysis_date.isoformat() if stats_query.last_analysis_date else None,
                    'top_repo_name': top_repo.repository_name if top_repo else None,
                    'top_repo_score': float(top_repo.overall_score) if top_repo else None,
                    'languages': [{'language': lang[0], 'count': lang[1]} for lang in languages]
                }
                
                logger.info(f"✅ Calculated repository stats for {username}")
                return stats
                
        except Exception as e:
            logger.error(f"❌ Error calculating repository stats for {username}: {str(e)}")
            return None
    
    def delete_repository_analysis(self, username: str, repository_slug: str) -> bool:
        """
        Delete a specific repository analysis
        
        Args:
            username: GitHub username
            repository_slug: Repository name
            
        Returns:
            bool: True if deleted, False if not found
        """
        try:
            from database.models.repository_analysis import RepositoryAnalysis
            
            with self.SessionLocal() as session:
                repository = session.query(RepositoryAnalysis).filter(
                    RepositoryAnalysis.github_username == username,
                    RepositoryAnalysis.repository_slug == repository_slug
                ).first()
                
                if repository:
                    session.delete(repository)
                    session.commit()
                    logger.info(f"✅ Deleted repository analysis: {username}/{repository_slug}")
                    return True
                else:
                    logger.warning(f"⚠️ Repository analysis not found for deletion: {username}/{repository_slug}")
                    return False
                
        except Exception as e:
            logger.error(f"❌ Error deleting repository analysis for {username}/{repository_slug}: {str(e)}")
            return False

# Global database service instance
db_service = DatabaseService()

def get_db_service() -> DatabaseService:
    """Get the global database service instance"""
    return db_service

def get_cached_db_service(redis_url: str = "redis://localhost:6379/0"):
    """Get the cached database service instance with Redis caching"""
    try:
        from database.cache.redis_cache import get_cached_db_service as _get_cached_service
        return _get_cached_service(db_service, redis_url)
    except ImportError as e:
        logger.warning(f"Redis caching not available: {str(e)}. Falling back to regular database service.")
        return db_service