"""
Enhanced SQLAlchemy UserProfile Model for BroskiesHub V3
Comprehensive model with 40+ columns, JSONB support, and helper methods
"""

from sqlalchemy import Column, Integer, String, Text, DECIMAL, DATE, TIME, Boolean, TIMESTAMP, BigInteger
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from datetime import datetime, date, time
from typing import Optional, Dict, Any, List
from cryptography.fernet import Fernet
import os
import logging

from database.config import Base

logger = logging.getLogger(__name__)

class UserProfile(Base):
    __tablename__ = 'user_profiles'
    
    # Primary identifier
    id = Column(Integer, primary_key=True)
    github_username = Column(String(100), unique=True, nullable=False, index=True)
    
    # Profile information
    email = Column(String(255))
    full_name = Column(String(200))
    profile_pic = Column(Text)
    company = Column(String(200))
    bio = Column(Text)
    description = Column(Text)
    links = Column(JSONB)  # Social links, portfolio, etc.
    
    # Geographic data (indexed for ranking)
    university = Column(String(200), index=True)
    district = Column(String(100), index=True)
    
    # Professional status (indexed for recruiter filtering)
    work_status = Column(String(50), index=True)  # 'ready_to_work', 'work_after_graduation', 'not_available'
    graduation_year = Column(Integer)
    mobile_number_encrypted = Column(Text)  # Encrypted for privacy
    
    # GitHub profile data
    github_created_on = Column(TIMESTAMP(timezone=True))
    github_updated_on = Column(TIMESTAMP(timezone=True))
    longest_streak = Column(Integer, default=0)
    github_streak = Column(Integer, default=0)  # Current GitHub streak
    
    # Repository statistics
    repos_fetched = Column(Integer, default=0)
    displayed_repos = Column(Integer, default=0)
    repo_count = Column(Integer, default=0)
    repo_evaluated = Column(Integer, default=0)
    
    # Scoring data (indexed for ranking)
    overall_score = Column(DECIMAL(5,2), index=True)
    activity_score = Column(DECIMAL(5,2))
    acid_scoring = Column(DECIMAL(5,2))
    importance_score = Column(DECIMAL(5,2))
    importance_category = Column(String(50))  # 'flagship', 'significant', 'supporting'
    
    # Code metrics (extracted from JSONB for fast queries)
    total_stars = Column(Integer, default=0, index=True)
    total_forks = Column(Integer, default=0)
    total_commits = Column(Integer, default=0, index=True)
    total_lines = Column(BigInteger, default=0)
    total_files = Column(Integer, default=0)
    
    # Language analysis
    language_count = Column(Integer, default=0)
    primary_language = Column(String(50), index=True)
    
    # Temporal data
    scan_date = Column(DATE)
    scan_time = Column(TIME)
    
    # Social metrics
    followers = Column(Integer, default=0)
    following = Column(Integer, default=0)
    public_repos = Column(Integer, default=0)
    
    # Master analysis column (JSONB) - Contains nested V3 data
    v3_analysis_data = Column(JSONB)
    
    # System fields
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    scan_completed = Column(Boolean, default=False)
    profile_completed = Column(Boolean, default=False)
    is_public = Column(Boolean, default=True)  # Visibility for recruiters
    
    def to_dict(self, include_sensitive: bool = False) -> Dict[str, Any]:
        """Convert to dictionary for API responses"""
        data = {
            'id': self.id,
            'github_username': self.github_username,
            'email': self.email,
            'full_name': self.full_name,
            'profile_pic': self.profile_pic,
            'company': self.company,
            'bio': self.bio,
            'description': self.description,
            'links': self.links,
            'university': self.university,
            'district': self.district,
            'work_status': self.work_status,
            'graduation_year': self.graduation_year,
            'github_created_on': self.github_created_on.isoformat() if self.github_created_on else None,
            'github_updated_on': self.github_updated_on.isoformat() if self.github_updated_on else None,
            'longest_streak': self.longest_streak,
            'repos_fetched': self.repos_fetched,
            'displayed_repos': self.displayed_repos,
            'repo_count': self.repo_count,
            'repo_evaluated': self.repo_evaluated,
            'overall_score': float(self.overall_score) if self.overall_score else None,
            'activity_score': float(self.activity_score) if self.activity_score else None,
            'acid_scoring': float(self.acid_scoring) if self.acid_scoring else None,
            'importance_score': float(self.importance_score) if self.importance_score else None,
            'importance_category': self.importance_category,
            'total_stars': self.total_stars,
            'total_forks': self.total_forks,
            'total_commits': self.total_commits,
            'total_lines': self.total_lines,
            'total_files': self.total_files,
            'language_count': self.language_count,
            'primary_language': self.primary_language,
            'scan_date': self.scan_date.isoformat() if self.scan_date else None,
            'followers': self.followers,
            'following': self.following,
            'public_repos': self.public_repos,
            'scan_completed': self.scan_completed,
            'profile_completed': self.profile_completed,
            'is_public': self.is_public,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_sensitive:
            data.update({
                'v3_analysis_data': self.v3_analysis_data,
                'mobile_number_encrypted': self.mobile_number_encrypted
            })
        
        return data
    
    def get_languages(self) -> List[Dict[str, Any]]:
        """Extract languages from JSONB data with enhanced calculation"""
        if not self.v3_analysis_data:
            return []
        
        # Try to get from nested v3_analysis_data
        nested_data = self.v3_analysis_data.get('v3_analysis_data', {})
        
        # Check if languages exist directly
        if 'languages' in nested_data:
            return nested_data['languages']
        
        # Extract from discovery insights (preferred source)
        if 'discovery_insights' in nested_data:
            insights = nested_data['discovery_insights']
            language_dist = insights.get('language_distribution', {})
            size_stats = insights.get('size_stats', {})
            total_size_kb = size_stats.get('total_size_kb', 0)
            
            if language_dist:
                languages = []
                total_repos = sum(language_dist.values())
                
                for lang, repo_count in language_dist.items():
                    # Calculate percentage based on repository count
                    percentage = (repo_count / total_repos * 100) if total_repos > 0 else 0
                    
                    # Estimate lines of code based on repository size and language
                    # Different languages have different average lines per KB
                    lines_per_kb = self._get_lines_per_kb_for_language(lang)
                    estimated_lines = int((total_size_kb * percentage / 100) * lines_per_kb)
                    
                    languages.append({
                        'name': lang,
                        'percentage': percentage,
                        'total_bytes': int(total_size_kb * percentage / 100 * 1024),  # Convert KB to bytes
                        'file_count': repo_count,
                        'total_lines': estimated_lines
                    })
                
                # Sort by percentage descending
                return sorted(languages, key=lambda x: x['percentage'], reverse=True)
        
        # Fallback: Extract from repositories if available
        repositories = nested_data.get('all_repositories', [])
        if not repositories:
            return []
        
        # Aggregate language data from all repositories
        language_stats = {}
        total_size = 0
        
        for repo in repositories:
            # Check both 'languages' (dict) and 'language' (string) fields
            repo_languages = repo.get('languages', {})
            primary_lang = repo.get('language')
            repo_size = repo.get('size', 0)  # Size in KB
            
            # If no languages dict but has primary language, use that
            if not repo_languages and primary_lang:
                repo_languages = {primary_lang: repo_size * 1024}  # Convert KB to bytes
            
            for lang, bytes_count in repo_languages.items():
                if lang and lang != 'null':  # Skip null/empty languages
                    if lang not in language_stats:
                        language_stats[lang] = {
                            'name': lang,
                            'total_bytes': 0,
                            'file_count': 0,
                            'repo_count': 0,
                            'total_size_kb': 0
                        }
                    language_stats[lang]['total_bytes'] += bytes_count
                    language_stats[lang]['file_count'] += 1
                    language_stats[lang]['repo_count'] += 1
                    language_stats[lang]['total_size_kb'] += repo_size
            
            total_size += repo_size
        
        # Convert to percentage and format
        languages = []
        total_bytes = sum(lang['total_bytes'] for lang in language_stats.values())
        
        for lang_data in language_stats.values():
            percentage = (lang_data['total_bytes'] / total_bytes * 100) if total_bytes > 0 else 0
            # Estimate lines of code based on language and size
            lines_per_kb = self._get_lines_per_kb_for_language(lang_data['name'])
            estimated_lines = int(lang_data['total_size_kb'] * lines_per_kb)
            
            languages.append({
                'name': lang_data['name'],
                'percentage': percentage,
                'total_bytes': lang_data['total_bytes'],
                'file_count': lang_data['file_count'],
                'total_lines': estimated_lines
            })
        
        # Sort by percentage descending
        return sorted(languages, key=lambda x: x['percentage'], reverse=True)
    
    def _get_lines_per_kb_for_language(self, language: str) -> float:
        """Get estimated lines of code per KB for different languages"""
        # Average lines per KB based on language characteristics
        lines_per_kb_map = {
            'JavaScript': 25,
            'TypeScript': 22,
            'Python': 30,
            'Java': 20,
            'C++': 18,
            'C': 18,
            'C#': 20,
            'HTML': 15,
            'CSS': 12,
            'PHP': 25,
            'Ruby': 28,
            'Go': 22,
            'Rust': 20,
            'Swift': 20,
            'Kotlin': 20,
            'Dart': 22,
            'Shell': 35,
            'PowerShell': 30,
            'SQL': 40,
            'JSON': 8,
            'YAML': 20,
            'Markdown': 50,
        }
        return lines_per_kb_map.get(language, 25)  # Default to 25 lines per KB
    
    def get_repositories(self) -> List[Dict[str, Any]]:
        """Extract repositories from JSONB data"""
        if not self.v3_analysis_data:
            return []
        
        # Try to get from nested v3_analysis_data
        nested_data = self.v3_analysis_data.get('v3_analysis_data', {})
        
        # Check different possible locations
        if 'repositories' in nested_data:
            return nested_data['repositories']
        elif 'all_repositories' in nested_data:
            return nested_data['all_repositories']
        
        return []
    
    def get_flagship_repos(self) -> List[Dict[str, Any]]:
        """Get flagship repositories"""
        repos = self.get_repositories()
        return [r for r in repos if r.get('importance_category') == 'flagship']
    
    def get_code_metrics(self) -> Dict[str, Any]:
        """Extract code metrics from JSONB data"""
        if self.v3_analysis_data and 'code_metrics' in self.v3_analysis_data:
            return self.v3_analysis_data['code_metrics']
        return {}
    
    def get_discovery_insights(self) -> Dict[str, Any]:
        """Extract discovery insights from JSONB data"""
        if self.v3_analysis_data and 'discovery_insights' in self.v3_analysis_data:
            return self.v3_analysis_data['discovery_insights']
        return {}
    
    def get_detailed_analysis(self) -> Dict[str, Any]:
        """Extract detailed analysis from JSONB data"""
        if self.v3_analysis_data and 'detailed_analysis' in self.v3_analysis_data:
            return self.v3_analysis_data['detailed_analysis']
        return {}
    
    def get_github_profile(self) -> Dict[str, Any]:
        """Extract GitHub profile data from JSONB"""
        if self.v3_analysis_data and 'github_profile' in self.v3_analysis_data:
            return self.v3_analysis_data['github_profile']
        return {}
    
    def get_ranking_context(self) -> Dict[str, Any]:
        """Extract ranking context from JSONB data"""
        if self.v3_analysis_data and 'ranking_context' in self.v3_analysis_data:
            return self.v3_analysis_data['ranking_context']
        return {}
    
    def decrypt_mobile_number(self) -> Optional[str]:
        """Decrypt mobile number if available"""
        if not self.mobile_number_encrypted:
            return None
        
        try:
            key = os.getenv('ENCRYPTION_KEY')
            if not key:
                logger.warning("ENCRYPTION_KEY not found in environment variables")
                return None
            
            cipher_suite = Fernet(key.encode())
            decrypted = cipher_suite.decrypt(self.mobile_number_encrypted.encode())
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Failed to decrypt mobile number: {str(e)}")
            return None
    
    def encrypt_mobile_number(self, mobile_number: str) -> None:
        """Encrypt and store mobile number"""
        if not mobile_number:
            return
        
        try:
            key = os.getenv('ENCRYPTION_KEY')
            if not key:
                logger.warning("ENCRYPTION_KEY not found in environment variables")
                return
            
            cipher_suite = Fernet(key.encode())
            encrypted = cipher_suite.encrypt(mobile_number.encode())
            self.mobile_number_encrypted = encrypted.decode()
        except Exception as e:
            logger.error(f"Failed to encrypt mobile number: {str(e)}")
    
    def is_recruiter_visible(self) -> bool:
        """Check if profile should be visible to recruiters"""
        return (
            self.is_public and 
            self.scan_completed and 
            self.profile_completed and
            self.overall_score is not None
        )
    
    def get_completion_percentage(self) -> float:
        """Calculate profile completion percentage"""
        total_fields = 10
        completed_fields = 0
        
        if self.full_name: completed_fields += 1
        if self.bio: completed_fields += 1
        if self.company: completed_fields += 1
        if self.university: completed_fields += 1
        if self.district: completed_fields += 1
        if self.work_status: completed_fields += 1
        if self.graduation_year: completed_fields += 1
        if self.mobile_number_encrypted: completed_fields += 1
        if self.links: completed_fields += 1
        if self.scan_completed: completed_fields += 1
        
        return (completed_fields / total_fields) * 100
    
    def get_language_distribution(self) -> Dict[str, float]:
        """Get language distribution from JSONB data"""
        languages = self.get_languages()
        if not languages:
            return {}
        
        return {lang['name']: lang.get('percentage', 0) for lang in languages}
    
    def get_repository_categories(self) -> Dict[str, int]:
        """Get repository categories count from JSONB data"""
        if self.v3_analysis_data and 'categories' in self.v3_analysis_data:
            return self.v3_analysis_data['categories']
        return {'flagship': 0, 'significant': 0, 'supporting': 0}
    
    def get_top_repositories(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get top repositories by importance score"""
        repos = self.get_repositories()
        if not repos:
            return []
        
        # Sort by importance_score descending
        sorted_repos = sorted(repos, key=lambda x: x.get('importance_score', 0), reverse=True)
        return sorted_repos[:limit]
    
    def get_language_expertise(self) -> List[Dict[str, Any]]:
        """Get languages sorted by expertise (lines of code)"""
        languages = self.get_languages()
        if not languages:
            return []
        
        # Sort by total_lines descending
        return sorted(languages, key=lambda x: x.get('total_lines', 0), reverse=True)
    
    def has_recent_activity(self, days: int = 30) -> bool:
        """Check if user has recent GitHub activity"""
        if not self.github_updated_on:
            return False
        
        from datetime import datetime, timedelta
        cutoff_date = datetime.now() - timedelta(days=days)
        return self.github_updated_on >= cutoff_date
    
    def get_activity_level(self) -> str:
        """Determine activity level based on commits and streak"""
        if self.total_commits >= 1000 and self.longest_streak >= 30:
            return "Very Active"
        elif self.total_commits >= 500 and self.longest_streak >= 15:
            return "Active"
        elif self.total_commits >= 100 and self.longest_streak >= 7:
            return "Moderate"
        elif self.total_commits >= 10:
            return "Light"
        else:
            return "Minimal"
    
    def get_skill_level(self) -> str:
        """Determine skill level based on overall score"""
        if not self.overall_score:
            return "Unrated"
        
        score = float(self.overall_score)
        if score >= 90:
            return "Expert"
        elif score >= 80:
            return "Advanced"
        elif score >= 70:
            return "Intermediate"
        elif score >= 60:
            return "Beginner"
        else:
            return "Novice"
    
    def __repr__(self):
        return f"<UserProfile(github_username='{self.github_username}', overall_score={self.overall_score})>"
    
    def __str__(self):
        return f"{self.github_username} ({self.get_skill_level()})"