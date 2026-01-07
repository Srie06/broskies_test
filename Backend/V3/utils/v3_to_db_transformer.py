"""
V3 Analysis Data Transformer for Database Storage
Transforms V3 scan results into the format expected by the PostgreSQL database
"""

from typing import Dict, Any, List
from datetime import datetime, date, time
import logging

logger = logging.getLogger(__name__)

class V3ToDBTransformer:
    """Transform V3 analysis results to database-compatible format"""
    
    @staticmethod
    def _make_json_serializable(obj):
        """Recursively convert objects to JSON-serializable format"""
        import json
        from datetime import datetime, date, time
        
        if isinstance(obj, dict):
            return {key: V3ToDBTransformer._make_json_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [V3ToDBTransformer._make_json_serializable(item) for item in obj]
        elif isinstance(obj, (datetime, date, time)):
            return obj.isoformat()
        elif hasattr(obj, '__dict__'):
            return V3ToDBTransformer._make_json_serializable(obj.__dict__)
        else:
            # Test if it's JSON serializable
            try:
                json.dumps(obj)
                return obj
            except (TypeError, ValueError):
                return str(obj)
    
    @staticmethod
    def transform_v3_results(v3_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform V3 analysis results into database-compatible format
        
        Args:
            v3_results: Complete V3 analysis results from scan_v3.py
            
        Returns:
            Dictionary formatted for database storage
        """
        try:
            # Calculate aggregate scores from repository results
            results = v3_results.get('results', [])
            
            if not results:
                logger.warning(f"No results found for user {v3_results.get('username')}")
                overall_score = 0
                quality_score = 0
                activity_score = 0
                authenticity_score = 0
            else:
                # Calculate average scores
                overall_score = sum(r.get('overall_score', 0) for r in results) / len(results)
                quality_score = sum(r.get('quality_score', 0) for r in results) / len(results)
                activity_score = sum(r.get('activity_score', 0) for r in results) / len(results)
                authenticity_score = sum(r.get('authenticity_score', 0) for r in results) / len(results)
            
            # Extract discovery insights
            discovery = v3_results.get('discovery_insights', {})
            detailed = v3_results.get('detailed_analysis', {})
            
            # Get language distribution
            language_dist = discovery.get('language_distribution', {})
            sorted_languages = sorted(language_dist.items(), key=lambda x: x[1], reverse=True)
            primary_language = sorted_languages[0][0] if sorted_languages else 'Unknown'
            
            # Get popularity stats
            popularity = discovery.get('popularity_stats', {})
            
            # Calculate total metrics from all repositories
            total_stars = popularity.get('total_stars', 0)
            total_forks = popularity.get('total_forks', 0)
            total_watchers = popularity.get('total_watchers', 0)
            
            # Count total files and lines from results
            total_files = 0
            total_lines = 0
            for repo in results:
                v2_analysis = repo.get('v2_analysis', {})
                complexity = v2_analysis.get('complexity_analysis', {})
                total_files += complexity.get('files_analyzed', 0)
                total_lines += complexity.get('total_lines', 0)
            
            # Determine importance category based on overall score
            if overall_score >= 80:
                importance_category = 'flagship'
            elif overall_score >= 60:
                importance_category = 'significant'
            else:
                importance_category = 'supporting'
            
            # Extract user profile data
            user_profile = v3_results.get('user_profile', {})
            
            # Build database-compatible format
            db_data = {
                # User identification
                'username': v3_results.get('username'),
                
                # User profile data from GitHub API
                'bio': user_profile.get('bio'),
                'company': user_profile.get('company'),
                'profile_pic': user_profile.get('avatar_url'),
                'email': user_profile.get('email'),
                
                # Scoring data
                'overall_score': round(overall_score, 2),
                'activity_score': round(activity_score, 2),
                'acid_scoring': round(quality_score, 2),  # Map quality_score to acid_scoring
                'importance_score': round(authenticity_score, 2),  # Map authenticity to importance
                'importance_category': importance_category,
                
                # Repository statistics
                'repo_count': discovery.get('total_repositories', 0),
                'repos_fetched': discovery.get('total_repositories', 0),
                'displayed_repos': detailed.get('successful_analyses', 0),
                'repo_evaluated': detailed.get('successful_analyses', 0),
                'public_repos': discovery.get('total_repositories', 0),
                
                # Code metrics
                'total_stars': total_stars,
                'total_forks': total_forks,
                'total_commits': 0,  # V3 doesn't track commits yet - Coming Soon
                'total_lines': total_lines,
                'total_files': total_files,
                
                # Language analysis
                'language_count': len(language_dist),
                'primary_language': primary_language,
                
                # Social metrics - now using real data from GitHub API
                'followers': user_profile.get('followers', 0),
                'following': user_profile.get('following', 0),
                
                # GitHub profile data - now using real data from GitHub API
                'github_created_on': user_profile.get('created_at'),
                'github_updated_on': user_profile.get('updated_at'),
                'longest_streak': 0,  # Coming Soon
                
                # System fields
                'scan_completed': True,
                'scan_date': datetime.utcnow().date().isoformat(),
                'scan_time': datetime.utcnow().time().isoformat(),
            }
            
            # Complete V3 analysis data stored in JSONB
            # This preserves all the detailed V3 analysis including activity data
            # Ensure it's JSON serializable by converting dates to strings
            v3_data_copy = V3ToDBTransformer._make_json_serializable(v3_results)
            
            # Ensure activity data is included
            if 'activity_data' in v3_results:
                v3_data_copy['activity_data'] = v3_results['activity_data']
            
            db_data['v3_analysis_data'] = v3_data_copy
            
            logger.info(f"✅ Transformed V3 results for {db_data['username']}: "
                       f"Score: {db_data['overall_score']:.1f}, "
                       f"Repos: {db_data['repo_count']}, "
                       f"Files: {db_data['total_files']}")
            
            return db_data
            
        except Exception as e:
            logger.error(f"❌ Error transforming V3 results: {str(e)}")
            raise
    
    @staticmethod
    def extract_repository_categories(v3_results: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Extract and categorize repositories from V3 results
        
        Returns:
            Dictionary with 'flagship', 'significant', and 'supporting' repository lists
        """
        results = v3_results.get('results', [])
        
        categories = {
            'flagship': [],
            'significant': [],
            'supporting': []
        }
        
        for repo in results:
            score = repo.get('overall_score', 0)
            
            repo_info = {
                'name': repo.get('repository', '').split('/')[-1],
                'full_name': repo.get('repository', ''),
                'score': score,
                'stars': repo.get('stars', 0),
                'language': repo.get('primary_language', 'Unknown'),
                'files_analyzed': repo.get('v2_analysis', {}).get('complexity_analysis', {}).get('files_analyzed', 0)
            }
            
            if score >= 80:
                categories['flagship'].append(repo_info)
            elif score >= 60:
                categories['significant'].append(repo_info)
            else:
                categories['supporting'].append(repo_info)
        
        # Sort each category by score
        for category in categories.values():
            category.sort(key=lambda x: x['score'], reverse=True)
        
        return categories
    
    @staticmethod
    def calculate_rankings(db_service, username: str) -> Dict[str, Any]:
        """
        Calculate user rankings after storing data
        
        Args:
            db_service: Database service instance
            username: GitHub username
            
        Returns:
            Dictionary with ranking information
        """
        try:
            # Get user rankings from database
            rankings = db_service.get_user_rankings(username)
            
            if rankings:
                logger.info(f"✅ Rankings calculated for {username}: "
                           f"Global: #{rankings.get('global_rank', 'N/A')}")
                return rankings
            else:
                logger.warning(f"⚠️ No rankings available for {username}")
                return {
                    'global_rank': None,
                    'university_rank': None,
                    'district_rank': None,
                    'message': 'Rankings will be available after profile completion'
                }
                
        except Exception as e:
            logger.error(f"❌ Error calculating rankings for {username}: {str(e)}")
            return {
                'error': str(e),
                'message': 'Rankings calculation failed'
            }
