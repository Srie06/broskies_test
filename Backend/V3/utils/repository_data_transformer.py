"""
Repository Data Transformer for V3 Analysis Results
Transforms V3 analysis results into individual repository analysis records
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)

class RepositoryDataTransformer:
    """
    Transforms V3 analysis results into individual repository analysis records
    for storage in the repository_analyses table
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def transform_v3_results_to_repositories(self, v3_results: Dict[str, Any], 
                                           scan_type: str = "self") -> List[Dict[str, Any]]:
        """
        Transform V3 analysis results into individual repository analysis records
        
        Args:
            v3_results: Complete V3 analysis results for a user
            scan_type: Type of scan ("self" or "external")
            
        Returns:
            List of repository analysis dictionaries ready for database storage
        """
        try:
            # Safety check: Only process self scans for repository storage
            if scan_type != "self":
                self.logger.warning(f"⚠️ Skipping repository storage for {scan_type} scan - only self scans are stored")
                return []
            
            username = v3_results.get('username')
            scan_session_id = str(uuid.uuid4())  # Generate unique session ID
            
            if not username:
                raise ValueError("Username not found in V3 results")
            
            repositories = []
            results = v3_results.get('results', [])
            
            self.logger.info(f"🔄 Transforming {len(results)} repositories for {username} (self scan)")
            
            for repo_result in results:
                try:
                    repo_data = self._transform_single_repository(
                        repo_result, username, scan_session_id
                    )
                    if repo_data:
                        repositories.append(repo_data)
                except Exception as e:
                    self.logger.error(f"❌ Error transforming repository {repo_result.get('repository', 'unknown')}: {str(e)}")
                    continue
            
            self.logger.info(f"✅ Successfully transformed {len(repositories)} repositories for {username}")
            return repositories
            
        except Exception as e:
            self.logger.error(f"❌ Error transforming V3 results to repositories: {str(e)}")
            return []
    
    def _transform_single_repository(self, repo_result: Dict[str, Any], 
                                   username: str, scan_session_id: str) -> Optional[Dict[str, Any]]:
        """
        Transform a single repository result into database format
        
        Args:
            repo_result: Single repository analysis result from V3
            username: GitHub username
            scan_session_id: Unique session identifier
            
        Returns:
            Repository analysis dictionary or None if transformation fails
        """
        try:
            repository_name = repo_result.get('repository', '')
            if not repository_name:
                return None
            
            # Parse repository owner and slug
            if '/' in repository_name:
                repository_owner, repository_slug = repository_name.split('/', 1)
            else:
                repository_owner = username
                repository_slug = repository_name
            
            # Extract scores
            overall_score = float(repo_result.get('overall_score', 0))
            quality_score = float(repo_result.get('quality_score', 0))
            activity_score = float(repo_result.get('activity_score', 0))
            authenticity_score = float(repo_result.get('authenticity_score', 0))
            
            # Extract repository metadata
            repo_info = repo_result.get('repository_info', {})
            
            # Extract file analysis data
            v2_analysis = repo_result.get('v2_analysis', {})
            complexity_analysis = v2_analysis.get('complexity_analysis', {})
            
            # Extract authenticity analysis
            authenticity_analysis = repo_result.get('authenticity_analysis', {})
            
            # Build repository analysis record
            repo_data = {
                'repository_name': repository_name,
                'repository_owner': repository_owner,
                'repository_slug': repository_slug,
                'github_username': username,
                
                # Repository metadata
                'primary_language': repo_info.get('language'),
                'stars': int(repo_info.get('stargazers_count', 0)),
                'forks': int(repo_info.get('forks_count', 0)),
                'repository_size': int(repo_info.get('size', 0)),
                'created_at': self._parse_datetime(repo_info.get('created_at')),
                'updated_at': self._parse_datetime(repo_info.get('updated_at')),
                
                # Analysis scores
                'overall_score': overall_score,
                'quality_score': quality_score,
                'activity_score': activity_score,
                'authenticity_score': authenticity_score,
                
                # File analysis details
                'files_discovered': int(complexity_analysis.get('files_discovered', 0)),
                'files_analyzed': int(complexity_analysis.get('files_analyzed', 0)),
                'total_functions': int(complexity_analysis.get('total_functions', 0)),
                'complexity_score': float(complexity_analysis.get('complexity_score', 0)),
                'average_complexity': float(complexity_analysis.get('average_complexity', 0)),
                
                # Authenticity analysis
                'bot_score': float(authenticity_analysis.get('bot_score', 0)),
                'regularity_score': float(authenticity_analysis.get('regularity_score', 0)),
                'authenticity_pattern': authenticity_analysis.get('pattern', 'Unknown'),
                
                # Analysis metadata
                'analysis_phase': repo_result.get('analysis_phase', 'Standard'),
                'analysis_success': repo_result.get('success', True),
                'processing_time_seconds': float(repo_result.get('processing_time_seconds', 0)),
                
                # Detailed analysis data (JSONB)
                'file_analysis_details': complexity_analysis.get('file_details', {}),
                'commit_analysis': repo_result.get('commit_analysis', {}),
                'v3_analysis_data': repo_result,  # Store complete V3 result
                
                # Timestamps
                'analyzed_at': datetime.utcnow(),
                'scan_session_id': scan_session_id
            }
            
            return repo_data
            
        except Exception as e:
            self.logger.error(f"❌ Error transforming single repository: {str(e)}")
            return None
    
    def _parse_datetime(self, date_string: Optional[str]) -> Optional[datetime]:
        """
        Parse ISO datetime string to datetime object
        
        Args:
            date_string: ISO format datetime string
            
        Returns:
            datetime object or None
        """
        if not date_string:
            return None
        
        try:
            # Handle GitHub's ISO format: 2023-01-01T12:00:00Z
            if date_string.endswith('Z'):
                date_string = date_string[:-1] + '+00:00'
            
            return datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        except Exception as e:
            self.logger.warning(f"⚠️ Could not parse datetime '{date_string}': {str(e)}")
            return None
    
    def save_repositories_to_database(self, repositories: List[Dict[str, Any]]) -> bool:
        """
        Save repository analysis records to database
        
        Args:
            repositories: List of repository analysis dictionaries
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            from database.services.database_service import get_db_service
            
            db_service = get_db_service()
            success_count = 0
            
            for repo_data in repositories:
                try:
                    if db_service.save_repository_analysis(repo_data):
                        success_count += 1
                except Exception as e:
                    self.logger.error(f"❌ Error saving repository {repo_data.get('repository_name')}: {str(e)}")
                    continue
            
            self.logger.info(f"✅ Successfully saved {success_count}/{len(repositories)} repositories to database")
            return success_count > 0
            
        except Exception as e:
            self.logger.error(f"❌ Error saving repositories to database: {str(e)}")
            return False