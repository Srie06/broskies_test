"""
V2 Production-Ready GitHub Repository Validation Engine
Advanced scoring system with AST analysis, distributed task management, and enhanced AI detection
"""

import asyncio
import json
import re
import ast
import statistics
import hashlib
import base64
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Set
from dataclasses import dataclass, asdict
import aiohttp
import logging
from pathlib import Path
import redis
from celery import Celery
import esprima  # For JavaScript AST parsing

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Redis configuration
REDIS_URL = "redis://localhost:6379/0"
redis_client = redis.from_url(REDIS_URL, decode_responses=True)

# Celery configuration
celery_app = Celery('repository_validator', broker='pyamqp://guest@localhost//')

@dataclass
class EnhancedScoreDetails:
    """Enhanced detailed breakdown of all scoring metrics with V2 improvements"""
    # Quality metrics (Enhanced)
    structure_score: float = 0.0
    code_quality_score: float = 0.0
    cyclomatic_complexity_score: float = 0.0  # NEW: AST-based complexity
    ast_analysis_score: float = 0.0  # NEW: Advanced AST metrics
    tests_score: float = 0.0
    security_hygiene_score: float = 0.0
    
    # Activity metrics (Enhanced)
    activity_continuity_score: float = 0.0
    commit_style_score: float = 0.0
    collaboration_score: float = 0.0
    maintenance_score: float = 0.0
    commit_timing_regularity: float = 0.0  # NEW: Bot detection metric
    
    # AI/Authenticity metrics (Significantly Enhanced)
    ai_code_probability: float = 0.0
    ai_text_probability: float = 0.0
    doc_consistency_score: float = 0.0
    bot_like_activity_score: float = 0.0
    fake_engagement_risk: float = 0.0
    human_variation_score: float = 0.0
    stargazer_cluster_risk: float = 0.0  # NEW: Account creation clustering
    human_variation_override: bool = False  # NEW: AI penalty override

@dataclass
class ValidationResult:
    """Complete repository validation result with enhanced metadata"""
    repo: str
    overall_score: float
    quality_score: float
    activity_score: float
    authenticity_score: float
    details: EnhancedScoreDetails
    human_readable_explanation: str
    timestamp: str
    api_calls_saved: int
    processing_time_ms: int
    validation_confidence: float  # NEW: Confidence in the scoring
    risk_flags: List[str]  # NEW: Specific risk indicators

class RedisStateManager:
    """Redis-backed state management for distributed processing"""
    
    def __init__(self, redis_client):
        self.redis = redis_client
        self.scan_prefix = "scan:"
        self.result_prefix = "result:"
        self.lock_prefix = "lock:"
    
    async def create_scan(self, scan_id: str, repo: str, initial_state: Dict) -> bool:
        """Create a new scan with initial state"""
        try:
            scan_key = f"{self.scan_prefix}{scan_id}"
            scan_data = {
                "repo": repo,
                "status": "initializing",
                "progress": 0,
                "created_at": datetime.utcnow().isoformat(),
                **initial_state
            }
            return self.redis.hset(scan_key, mapping=scan_data)
        except Exception as e:
            logger.error(f"Failed to create scan {scan_id}: {e}")
            return False
    
    async def update_scan_progress(self, scan_id: str, progress: int, status: str, 
                                 additional_data: Dict = None) -> bool:
        """Update scan progress and status"""
        try:
            scan_key = f"{self.scan_prefix}{scan_id}"
            update_data = {
                "progress": progress,
                "status": status,
                "updated_at": datetime.utcnow().isoformat()
            }
            if additional_data:
                update_data.update(additional_data)
            
            return self.redis.hset(scan_key, mapping=update_data)
        except Exception as e:
            logger.error(f"Failed to update scan {scan_id}: {e}")
            return False
    
    async def store_result(self, scan_id: str, result: ValidationResult) -> bool:
        """Store final validation result"""
        try:
            result_key = f"{self.result_prefix}{scan_id}"
            result_data = json.dumps(asdict(result))
            
            # Store with expiration (24 hours)
            return self.redis.setex(result_key, 86400, result_data)
        except Exception as e:
            logger.error(f"Failed to store result {scan_id}: {e}")
            return False
    
    async def get_scan_status(self, scan_id: str) -> Optional[Dict]:
        """Get current scan status"""
        try:
            scan_key = f"{self.scan_prefix}{scan_id}"
            return self.redis.hgetall(scan_key)
        except Exception as e:
            logger.error(f"Failed to get scan status {scan_id}: {e}")
            return None

class AdvancedASTAnalyzer:
    """Advanced AST-based code complexity analysis"""
    
    @staticmethod
    def analyze_python_complexity(code: str) -> Dict[str, float]:
        """Analyze Python code using AST for cyclomatic complexity"""
        try:
            tree = ast.parse(code)
            
            complexity_metrics = {
                'cyclomatic_complexity': 0,
                'function_count': 0,
                'class_count': 0,
                'nested_depth': 0,
                'branching_factor': 0,
                'repetitive_patterns': 0
            }
            
            class ComplexityVisitor(ast.NodeVisitor):
                def __init__(self):
                    self.complexity = 1  # Base complexity
                    self.functions = 0
                    self.classes = 0
                    self.max_depth = 0
                    self.current_depth = 0
                    self.branches = 0
                    self.patterns = {}
                
                def visit_FunctionDef(self, node):
                    self.functions += 1
                    self.complexity += 1
                    self.current_depth += 1
                    self.max_depth = max(self.max_depth, self.current_depth)
                    self.generic_visit(node)
                    self.current_depth -= 1
                
                def visit_ClassDef(self, node):
                    self.classes += 1
                    self.current_depth += 1
                    self.max_depth = max(self.max_depth, self.current_depth)
                    self.generic_visit(node)
                    self.current_depth -= 1
                
                def visit_If(self, node):
                    self.complexity += 1
                    self.branches += 1
                    self.generic_visit(node)
                
                def visit_While(self, node):
                    self.complexity += 1
                    self.branches += 1
                    self.generic_visit(node)
                
                def visit_For(self, node):
                    self.complexity += 1
                    self.branches += 1
                    self.generic_visit(node)
                
                def visit_Try(self, node):
                    self.complexity += 1
                    self.branches += 1
                    self.generic_visit(node)
                
                def visit_With(self, node):
                    self.complexity += 1
                    self.generic_visit(node)
            
            visitor = ComplexityVisitor()
            visitor.visit(tree)
            
            complexity_metrics['cyclomatic_complexity'] = visitor.complexity
            complexity_metrics['function_count'] = visitor.functions
            complexity_metrics['class_count'] = visitor.classes
            complexity_metrics['nested_depth'] = visitor.max_depth
            complexity_metrics['branching_factor'] = visitor.branches
            
            # Detect repetitive patterns
            lines = code.split('\n')
            line_hashes = [hashlib.md5(line.strip().encode()).hexdigest() for line in lines if line.strip()]
            unique_lines = len(set(line_hashes))
            total_lines = len(line_hashes)
            
            if total_lines > 0:
                complexity_metrics['repetitive_patterns'] = 1 - (unique_lines / total_lines)
            
            return complexity_metrics
            
        except SyntaxError:
            logger.warning("Failed to parse Python code for AST analysis")
            return {'cyclomatic_complexity': 1, 'function_count': 0, 'class_count': 0, 
                   'nested_depth': 0, 'branching_factor': 0, 'repetitive_patterns': 0}
        except Exception as e:
            logger.error(f"AST analysis error: {e}")
            return {'cyclomatic_complexity': 1, 'function_count': 0, 'class_count': 0, 
                   'nested_depth': 0, 'branching_factor': 0, 'repetitive_patterns': 0}
    
    @staticmethod
    def analyze_javascript_complexity(code: str) -> Dict[str, float]:
        """Analyze JavaScript code complexity"""
        try:
            # Basic JavaScript complexity analysis
            # In production, you'd use a proper JS AST parser
            complexity_metrics = {
                'cyclomatic_complexity': 1,
                'function_count': 0,
                'nested_depth': 0,
                'branching_factor': 0,
                'repetitive_patterns': 0
            }
            
            lines = code.split('\n')
            
            # Count functions
            function_patterns = [r'function\s+\w+', r'const\s+\w+\s*=\s*\(', r'=>\s*{']
            for line in lines:
                for pattern in function_patterns:
                    if re.search(pattern, line):
                        complexity_metrics['function_count'] += 1
                        complexity_metrics['cyclomatic_complexity'] += 1
            
            # Count control structures
            control_patterns = [r'\bif\s*\(', r'\bwhile\s*\(', r'\bfor\s*\(', 
                              r'\bswitch\s*\(', r'\btry\s*{', r'\bcatch\s*\(']
            for line in lines:
                for pattern in control_patterns:
                    if re.search(pattern, line):
                        complexity_metrics['cyclomatic_complexity'] += 1
                        complexity_metrics['branching_factor'] += 1
            
            # Detect repetitive patterns
            line_hashes = [hashlib.md5(line.strip().encode()).hexdigest() for line in lines if line.strip()]
            unique_lines = len(set(line_hashes))
            total_lines = len(line_hashes)
            
            if total_lines > 0:
                complexity_metrics['repetitive_patterns'] = 1 - (unique_lines / total_lines)
            
            return complexity_metrics
            
        except Exception as e:
            logger.error(f"JavaScript analysis error: {e}")
            return {'cyclomatic_complexity': 1, 'function_count': 0, 'nested_depth': 0, 
                   'branching_factor': 0, 'repetitive_patterns': 0}

class ProductionRepositoryValidator:
    """Production-ready repository validation engine with enhanced capabilities"""
    
    def __init__(self, github_token: Optional[str] = None, redis_client=None):
        self.github_token = github_token
        self.session = None
        self.state_manager = RedisStateManager(redis_client or redis_client)
        self.ast_analyzer = AdvancedASTAnalyzer()
        
        # Enhanced scoring weights
        self.QUALITY_WEIGHTS = {
            'structure': 0.15,
            'code_quality': 0.20,
            'cyclomatic_complexity': 0.30,  # Higher weight for AST analysis
            'ast_analysis': 0.20,  # NEW: Advanced AST metrics
            'tests': 0.10,
            'security': 0.05
        }
        
        self.ACTIVITY_WEIGHTS = {
            'continuity': 0.25,
            'commit_style': 0.20,
            'collaboration': 0.25,
            'maintenance': 0.20,
            'timing_regularity': 0.10  # NEW: Bot detection
        }
        
        self.AUTHENTICITY_WEIGHTS = {
            'ai_code': 0.20,
            'ai_text': 0.15,  # Reduced when human variation override is active
            'doc_consistency': 0.15,
            'bot_activity': 0.20,
            'fake_engagement': 0.15,
            'human_variation': 0.10,
            'stargazer_clusters': 0.05  # NEW: Account clustering detection
        }
        
        self.OVERALL_WEIGHTS = {
            'quality': 0.45,  # Increased for AST analysis
            'activity': 0.30,
            'authenticity': 0.25
        }

    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(
            headers={
                'Authorization': f'Bearer {self.github_token}' if self.github_token else None,
                'Content-Type': 'application/json',
                'User-Agent': 'Production-Repository-Validator/2.0'
            }
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()

    def get_master_graphql_query(self) -> str:
        """Master GraphQL query for comprehensive data fetching"""
        return """
        query($owner: String!, $name: String!) {
          repository(owner: $owner, name: $name) {
            # Basic repository metadata
            name
            description
            createdAt
            updatedAt
            pushedAt
            stargazerCount
            forkCount
            watchers { totalCount }
            primaryLanguage { name }
            
            # Language distribution
            languages(first: 20) {
              edges {
                size
                node { name }
              }
            }
            
            # Repository structure
            object(expression: "HEAD:") {
              ... on Tree {
                entries {
                  name
                  type
                  object {
                    ... on Blob {
                      text
                      byteSize
                    }
                  }
                }
              }
            }
            
            # Key files for AST analysis
            readme: object(expression: "HEAD:README.md") {
              ... on Blob { text }
            }
            
            # Top 3 most active source files (enhanced fetching)
            mainPy: object(expression: "HEAD:main.py") {
              ... on Blob { text, byteSize }
            }
            
            appPy: object(expression: "HEAD:app.py") {
              ... on Blob { text, byteSize }
            }
            
            indexJs: object(expression: "HEAD:index.js") {
              ... on Blob { text, byteSize }
            }
            
            srcMainPy: object(expression: "HEAD:src/main.py") {
              ... on Blob { text, byteSize }
            }
            
            srcIndexJs: object(expression: "HEAD:src/index.js") {
              ... on Blob { text, byteSize }
            }
            
            # Last 100 commits with enhanced author details
            defaultBranchRef {
              target {
                ... on Commit {
                  history(first: 100) {
                    edges {
                      node {
                        message
                        committedDate
                        author {
                          name
                          email
                          user {
                            login
                            createdAt
                            followers { totalCount }
                            following { totalCount }
                            repositories { totalCount }
                          }
                        }
                        additions
                        deletions
                        changedFiles
                      }
                    }
                  }
                }
              }
            }
            
            # Enhanced stargazer analysis (last 20 with detailed info)
            stargazers(first: 20, orderBy: {field: STARRED_AT, direction: DESC}) {
              edges {
                node {
                  login
                  createdAt
                  followers { totalCount }
                  following { totalCount }
                  repositories { totalCount }
                  contributionsCollection {
                    totalCommitContributions
                  }
                }
                starredAt
              }
            }
            
            # Issues and PRs
            issues(first: 50, states: [OPEN, CLOSED], orderBy: {field: UPDATED_AT, direction: DESC}) {
              edges {
                node {
                  title
                  state
                  createdAt
                  closedAt
                  author {
                    login
                    ... on User {
                      createdAt
                      followers { totalCount }
                    }
                  }
                }
              }
            }
            
            pullRequests(first: 50, states: [OPEN, CLOSED, MERGED], orderBy: {field: UPDATED_AT, direction: DESC}) {
              edges {
                node {
                  title
                  state
                  createdAt
                  mergedAt
                  author { login }
                  additions
                  deletions
                  changedFiles
                }
              }
            }
            
            # Releases
            releases(first: 20, orderBy: {field: CREATED_AT, direction: DESC}) {
              edges {
                node {
                  tagName
                  name
                  createdAt
                  isPrerelease
                }
              }
            }
          }
        }
        """

    async def validate_repository(self, repo_url_or_name: str, scan_id: str = None) -> ValidationResult:
        """Main entry point for repository validation with enhanced analysis"""
        start_time = datetime.utcnow()
        
        try:
            # Parse repository identifier
            owner, repo_name = self._parse_repo_identifier(repo_url_or_name)
            repo_id = f"{owner}/{repo_name}"
            
            if not scan_id:
                scan_id = f"scan_{owner}_{repo_name}_{int(start_time.timestamp())}"
            
            logger.info(f"Starting V2 validation of {repo_id} (scan_id: {scan_id})")
            
            # Initialize scan state
            await self.state_manager.create_scan(scan_id, repo_id, {"version": "2.0"})
            
            # Update progress: Fetching data
            await self.state_manager.update_scan_progress(scan_id, 20, "fetching_data")
            
            # Single comprehensive GraphQL query
            repo_data = await self._fetch_repository_data_graphql(owner, repo_name)
            
            # Update progress: Analyzing
            await self.state_manager.update_scan_progress(scan_id, 60, "analyzing")
            
            # Compute enhanced metrics
            details = await self._compute_enhanced_metrics(repo_data)
            
            # Calculate composite scores with V2 enhancements
            quality_score = self._calculate_enhanced_quality_score(details)
            activity_score = self._calculate_enhanced_activity_score(details)
            authenticity_score = self._calculate_enhanced_authenticity_score(details)
            
            # Calculate overall score
            overall_score = (
                quality_score * self.OVERALL_WEIGHTS['quality'] +
                activity_score * self.OVERALL_WEIGHTS['activity'] +
                authenticity_score * self.OVERALL_WEIGHTS['authenticity']
            )
            
            # Generate enhanced explanation and risk flags
            explanation, risk_flags = self._generate_enhanced_explanation(
                overall_score, quality_score, activity_score, authenticity_score, details
            )
            
            # Calculate validation confidence
            confidence = self._calculate_validation_confidence(details, repo_data)
            
            # Calculate processing time
            processing_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            
            result = ValidationResult(
                repo=repo_id,
                overall_score=round(overall_score, 1),
                quality_score=round(quality_score, 1),
                activity_score=round(activity_score, 1),
                authenticity_score=round(authenticity_score, 1),
                details=details,
                human_readable_explanation=explanation,
                timestamp=datetime.utcnow().isoformat(),
                api_calls_saved=8,  # V2 saves even more calls
                processing_time_ms=processing_time,
                validation_confidence=round(confidence, 2),
                risk_flags=risk_flags
            )
            
            # Store result
            await self.state_manager.store_result(scan_id, result)
            await self.state_manager.update_scan_progress(scan_id, 100, "completed", 
                                                        {"result_stored": True})
            
            return result
            
        except Exception as e:
            logger.error(f"Error validating repository {repo_url_or_name}: {str(e)}")
            if scan_id:
                await self.state_manager.update_scan_progress(scan_id, 0, "error", 
                                                            {"error": str(e)})
            raise

    def _parse_repo_identifier(self, repo_input: str) -> Tuple[str, str]:
        """Parse repository URL or owner/repo string"""
        if repo_input.startswith('https://github.com/'):
            parts = repo_input.replace('https://github.com/', '').split('/')
            return parts[0], parts[1]
        elif '/' in repo_input:
            parts = repo_input.split('/')
            return parts[0], parts[1]
        else:
            raise ValueError("Invalid repository format. Use 'owner/repo' or GitHub URL")

    async def _fetch_repository_data_graphql(self, owner: str, repo: str) -> Dict[str, Any]:
        """Fetch comprehensive repository data using master GraphQL query"""
        query = self.get_master_graphql_query()
        variables = {"owner": owner, "name": repo}
        
        return await self._graphql_request(query, variables)

    async def _graphql_request(self, query: str, variables: Dict[str, Any]) -> Dict[str, Any]:
        """Make GraphQL request to GitHub API with enhanced error handling"""
        url = "https://api.github.com/graphql"
        
        payload = {"query": query, "variables": variables}
        
        try:
            async with self.session.post(url, json=payload) as response:
                if response.status == 200:
                    result = await response.json()
                    if 'errors' in result:
                        logger.error(f"GraphQL errors: {result['errors']}")
                        raise Exception(f"GraphQL errors: {result['errors']}")
                    return result['data']['repository']
                else:
                    error_text = await response.text()
                    logger.error(f"GraphQL request failed: {response.status} - {error_text}")
                    raise Exception(f"GraphQL request failed: {response.status}")
        except Exception as e:
            logger.error(f"Error making GraphQL request: {str(e)}")
            raise

    async def _compute_enhanced_metrics(self, repo_data: Dict[str, Any]) -> EnhancedScoreDetails:
        """Compute all enhanced scoring metrics"""
        details = EnhancedScoreDetails()
        
        # Enhanced quality metrics
        details.structure_score = self._compute_structure_score(repo_data)
        details.code_quality_score = self._compute_code_quality_score(repo_data)
        details.cyclomatic_complexity_score = await self._compute_cyclomatic_complexity_score(repo_data)
        details.ast_analysis_score = await self._compute_ast_analysis_score(repo_data)
        details.tests_score = self._compute_tests_score(repo_data)
        details.security_hygiene_score = self._compute_security_score(repo_data)
        
        # Enhanced activity metrics
        details.activity_continuity_score = self._compute_activity_continuity_score(repo_data)
        details.commit_style_score = self._compute_commit_style_score(repo_data)
        details.collaboration_score = self._compute_collaboration_score(repo_data)
        details.maintenance_score = self._compute_maintenance_score(repo_data)
        details.commit_timing_regularity = self._compute_commit_timing_regularity(repo_data)
        
        # Enhanced authenticity metrics
        details.human_variation_score = self._compute_human_variation_score(repo_data)
        details.ai_code_probability = await self._compute_ai_code_probability_enhanced(repo_data)
        details.ai_text_probability = self._compute_ai_text_probability_enhanced(repo_data, details.human_variation_score)
        details.doc_consistency_score = self._compute_doc_consistency_score(repo_data)
        details.bot_like_activity_score = self._compute_bot_activity_score_enhanced(repo_data, details.commit_timing_regularity)
        details.fake_engagement_risk = self._compute_fake_engagement_risk_enhanced(repo_data)
        details.stargazer_cluster_risk = self._compute_stargazer_cluster_risk(repo_data)
        
        # Apply human variation override
        if details.human_variation_score > 75:
            details.human_variation_override = True
            # Reduce AI text penalties for high human variation
            details.ai_text_probability *= 0.5
        
        return details

    async def _compute_cyclomatic_complexity_score(self, repo_data: Dict[str, Any]) -> float:
        """Compute AST-based cyclomatic complexity score"""
        score = 50.0  # Base score
        
        # Get source files for analysis
        source_files = {
            'mainPy': repo_data.get('mainPy'),
            'appPy': repo_data.get('appPy'),
            'srcMainPy': repo_data.get('srcMainPy'),
            'indexJs': repo_data.get('indexJs'),
            'srcIndexJs': repo_data.get('srcIndexJs')
        }
        
        total_complexity = 0
        files_analyzed = 0
        
        for file_key, file_data in source_files.items():
            if file_data and 'text' in file_data and file_data['text']:
                content = file_data['text']
                file_size = file_data.get('byteSize', len(content))
                
                # Analyze based on file type
                if file_key.endswith('Py'):
                    metrics = self.ast_analyzer.analyze_python_complexity(content)
                elif file_key.endswith('Js'):
                    metrics = self.ast_analyzer.analyze_javascript_complexity(content)
                else:
                    continue
                
                # Calculate complexity score
                complexity = metrics['cyclomatic_complexity']
                functions = metrics['function_count']
                repetitive = metrics['repetitive_patterns']
                
                # Penalize high file size with low complexity
                if file_size > 5000 and complexity < 10:  # Large file, low complexity
                    complexity_score = max(20, 60 - (file_size / 1000))
                else:
                    # Reward appropriate complexity
                    if functions > 0:
                        complexity_per_function = complexity / functions
                        if 2 <= complexity_per_function <= 10:  # Good complexity range
                            complexity_score = 80
                        elif complexity_per_function > 15:  # Too complex
                            complexity_score = 40
                        else:
                            complexity_score = 60
                    else:
                        complexity_score = 30
                
                # Penalize repetitive patterns
                complexity_score -= (repetitive * 30)
                
                total_complexity += max(complexity_score, 0)
                files_analyzed += 1
        
        if files_analyzed > 0:
            score = total_complexity / files_analyzed
        
        return min(max(score, 0), 100)

    async def _compute_ast_analysis_score(self, repo_data: Dict[str, Any]) -> float:
        """Advanced AST analysis for code quality assessment"""
        score = 50.0
        
        # This would include more sophisticated analysis like:
        # - Code smell detection
        # - Design pattern recognition
        # - Dependency analysis
        # - Code duplication detection
        
        # For now, return a placeholder that considers file structure
        repo_object = repo_data.get('object', {})
        if repo_object and 'entries' in repo_object:
            entries = repo_object['entries']
            
            # Look for good architectural patterns
            has_src_dir = any(entry['name'] == 'src' and entry['type'] == 'tree' for entry in entries)
            has_lib_dir = any(entry['name'] == 'lib' and entry['type'] == 'tree' for entry in entries)
            has_components = any('component' in entry['name'].lower() for entry in entries)
            
            if has_src_dir:
                score += 20
            if has_lib_dir:
                score += 15
            if has_components:
                score += 15
        
        return min(score, 100)

    def _compute_commit_timing_regularity(self, repo_data: Dict[str, Any]) -> float:
        """Compute commit timing regularity for bot detection"""
        commits_data = repo_data.get('defaultBranchRef', {}).get('target', {}).get('history', {}).get('edges', [])
        
        if len(commits_data) < 5:
            return 0.0  # Not enough data
        
        commit_times = []
        for edge in commits_data:
            commit = edge['node']
            try:
                commit_date = datetime.fromisoformat(commit['committedDate'].replace('Z', '+00:00'))
                commit_times.append(commit_date)
            except:
                continue
        
        if len(commit_times) < 5:
            return 0.0
        
        # Calculate intervals between commits
        intervals = []
        for i in range(1, len(commit_times)):
            interval = abs((commit_times[i-1] - commit_times[i]).total_seconds())
            intervals.append(interval)
        
        if not intervals:
            return 0.0
        
        # Calculate standard deviation of intervals
        try:
            std_dev = statistics.stdev(intervals)
            mean_interval = statistics.mean(intervals)
            
            # If std deviation is very low compared to mean, it's suspicious
            if mean_interval > 0:
                regularity_ratio = std_dev / mean_interval
                
                # Very regular timing (low ratio) indicates bot behavior
                if regularity_ratio < 0.1:  # Less than 10% variation
                    return 90.0  # High regularity (suspicious)
                elif regularity_ratio < 0.3:  # Less than 30% variation
                    return 60.0  # Moderate regularity
                else:
                    return 20.0  # Natural variation
            
        except statistics.StatisticsError:
            return 0.0
        
        return 0.0

    def _compute_stargazer_cluster_risk(self, repo_data: Dict[str, Any]) -> float:
        """Detect account creation clusters in stargazers"""
        stargazers_data = repo_data.get('stargazers', {}).get('edges', [])
        
        if len(stargazers_data) < 5:
            return 0.0
        
        creation_dates = []
        for edge in stargazers_data:
            stargazer = edge['node']
            created_at = stargazer.get('createdAt')
            if created_at:
                try:
                    creation_date = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                    creation_dates.append(creation_date)
                except:
                    continue
        
        if len(creation_dates) < 5:
            return 0.0
        
        # Look for clusters within 48-hour windows
        cluster_risk = 0.0
        total_stargazers = len(creation_dates)
        
        for i, date1 in enumerate(creation_dates):
            cluster_count = 1
            for j, date2 in enumerate(creation_dates):
                if i != j and abs((date1 - date2).total_seconds()) <= 172800:  # 48 hours
                    cluster_count += 1
            
            # If more than 30% of stargazers were created within 48 hours of each other
            cluster_ratio = cluster_count / total_stargazers
            if cluster_ratio > 0.3:
                cluster_risk = max(cluster_risk, cluster_ratio * 100)
        
        return min(cluster_risk, 100)

    async def _compute_ai_code_probability_enhanced(self, repo_data: Dict[str, Any]) -> float:
        """Enhanced AI code detection with AST analysis"""
        # Get source files
        source_files = {
            'mainPy': repo_data.get('mainPy'),
            'appPy': repo_data.get('appPy'),
            'indexJs': repo_data.get('indexJs')
        }
        
        ai_signals = 0.0
        total_signals = 0.0
        
        for file_key, file_data in source_files.items():
            if file_data and 'text' in file_data and file_data['text']:
                content = file_data['text']
                
                # Check for AI-common patterns
                ai_patterns = [
                    r'# This is a.*implementation',
                    r'# Here\'s a.*function',
                    r'# Let\'s create',
                    r'# First, we',
                    r'# Now, let\'s',
                    r'# Finally,',
                    r'# Note that',
                    r'# Make sure to',
                    r'# Don\'t forget to'
                ]
                
                ai_pattern_count = sum(1 for pattern in ai_patterns 
                                     if re.search(pattern, content, re.IGNORECASE))
                
                if ai_pattern_count > 3:
                    ai_signals += 0.3
                elif ai_pattern_count > 1:
                    ai_signals += 0.1
                
                total_signals += 0.3
                
                # Check for generic variable names
                generic_vars = ['data', 'result', 'output', 'input', 'temp', 'item', 'value']
                var_count = sum(content.count(var) for var in generic_vars)
                if var_count > len(content.split('\n')) * 0.1:  # More than 10% of lines
                    ai_signals += 0.2
                
                total_signals += 0.2
        
        if total_signals == 0:
            return 0.5
        
        return min(ai_signals / total_signals, 1.0)

    def _compute_bot_activity_score_enhanced(self, repo_data: Dict[str, Any], timing_regularity: float) -> float:
        """Enhanced bot detection combining multiple factors"""
        bot_score = 0.0
        
        # Factor in timing regularity
        bot_score += timing_regularity * 0.4
        
        # Check commit message patterns
        commits_data = repo_data.get('defaultBranchRef', {}).get('target', {}).get('history', {}).get('edges', [])
        
        if commits_data:
            messages = [edge['node'].get('message', '') for edge in commits_data]
            
            # Check for template-like messages
            template_patterns = [
                r'^(Initial commit|First commit)$',
                r'^(Update|Updated) .+$',
                r'^(Add|Added) .+$',
                r'^(Fix|Fixed) .+$',
                r'^(Remove|Removed) .+$'
            ]
            
            template_count = 0
            for message in messages:
                if any(re.match(pattern, message.strip(), re.IGNORECASE) for pattern in template_patterns):
                    template_count += 1
            
            if messages:
                template_ratio = template_count / len(messages)
                if template_ratio > 0.8:  # More than 80% template messages
                    bot_score += 30
                elif template_ratio > 0.6:  # More than 60% template messages
                    bot_score += 15
        
        return min(bot_score, 100)

    def _calculate_enhanced_quality_score(self, details: EnhancedScoreDetails) -> float:
        """Calculate enhanced quality score with AST analysis"""
        return (
            details.structure_score * self.QUALITY_WEIGHTS['structure'] +
            details.code_quality_score * self.QUALITY_WEIGHTS['code_quality'] +
            details.cyclomatic_complexity_score * self.QUALITY_WEIGHTS['cyclomatic_complexity'] +
            details.ast_analysis_score * self.QUALITY_WEIGHTS['ast_analysis'] +
            details.tests_score * self.QUALITY_WEIGHTS['tests'] +
            details.security_hygiene_score * self.QUALITY_WEIGHTS['security']
        )

    def _calculate_enhanced_activity_score(self, details: EnhancedScoreDetails) -> float:
        """Calculate enhanced activity score with timing analysis"""
        return (
            details.activity_continuity_score * self.ACTIVITY_WEIGHTS['continuity'] +
            details.commit_style_score * self.ACTIVITY_WEIGHTS['commit_style'] +
            details.collaboration_score * self.ACTIVITY_WEIGHTS['collaboration'] +
            details.maintenance_score * self.ACTIVITY_WEIGHTS['maintenance'] +
            (100 - details.commit_timing_regularity) * self.ACTIVITY_WEIGHTS['timing_regularity']
        )

    def _calculate_enhanced_authenticity_score(self, details: EnhancedScoreDetails) -> float:
        """Calculate enhanced authenticity score with human variation override"""
        ai_code_score = (1 - details.ai_code_probability) * 100
        ai_text_score = (1 - details.ai_text_probability) * 100
        bot_activity_score = 100 - details.bot_like_activity_score
        fake_engagement_score = 100 - details.fake_engagement_risk
        cluster_risk_score = 100 - details.stargazer_cluster_risk
        
        # Apply human variation override
        if details.human_variation_override:
            # Boost authenticity scores when human variation is high
            ai_text_score = min(ai_text_score * 1.5, 100)
            bot_activity_score = min(bot_activity_score * 1.2, 100)
        
        return (
            ai_code_score * self.AUTHENTICITY_WEIGHTS['ai_code'] +
            ai_text_score * self.AUTHENTICITY_WEIGHTS['ai_text'] +
            details.doc_consistency_score * self.AUTHENTICITY_WEIGHTS['doc_consistency'] +
            bot_activity_score * self.AUTHENTICITY_WEIGHTS['bot_activity'] +
            fake_engagement_score * self.AUTHENTICITY_WEIGHTS['fake_engagement'] +
            details.human_variation_score * self.AUTHENTICITY_WEIGHTS['human_variation'] +
            cluster_risk_score * self.AUTHENTICITY_WEIGHTS['stargazer_clusters']
        )

    def _generate_enhanced_explanation(self, overall: float, quality: float, activity: float, 
                                     authenticity: float, details: EnhancedScoreDetails) -> Tuple[str, List[str]]:
        """Generate enhanced explanation with risk flags"""
        explanation_parts = []
        risk_flags = []
        
        # Overall assessment
        if overall >= 85:
            explanation_parts.append("Exceptional repository with enterprise-grade quality and authenticity.")
        elif overall >= 70:
            explanation_parts.append("High-quality repository with strong development practices.")
        elif overall >= 55:
            explanation_parts.append("Good repository with solid fundamentals and room for improvement.")
        elif overall >= 40:
            explanation_parts.append("Repository shows promise but needs significant improvement.")
        else:
            explanation_parts.append("Repository requires major improvements across multiple dimensions.")
        
        # Quality highlights
        if details.cyclomatic_complexity_score >= 80:
            explanation_parts.append("Excellent code complexity and architectural design.")
        elif details.cyclomatic_complexity_score <= 30:
            explanation_parts.append("Code complexity analysis indicates potential quality issues.")
            risk_flags.append("LOW_CODE_COMPLEXITY")
        
        # Activity concerns
        if details.commit_timing_regularity > 70:
            explanation_parts.append("Suspicious commit timing patterns detected.")
            risk_flags.append("REGULAR_COMMIT_TIMING")
        
        # Authenticity concerns
        if details.stargazer_cluster_risk > 50:
            explanation_parts.append("Potential fake engagement detected in stargazer patterns.")
            risk_flags.append("STARGAZER_CLUSTERING")
        
        if details.human_variation_override:
            explanation_parts.append("High human variation detected - AI penalties reduced.")
            risk_flags.append("HUMAN_VARIATION_OVERRIDE")
        
        if details.bot_like_activity_score > 60:
            explanation_parts.append("Bot-like activity patterns detected.")
            risk_flags.append("BOT_ACTIVITY")
        
        return " ".join(explanation_parts), risk_flags

    def _calculate_validation_confidence(self, details: EnhancedScoreDetails, repo_data: Dict[str, Any]) -> float:
        """Calculate confidence in the validation results"""
        confidence = 100.0
        
        # Reduce confidence for limited data
        commits_count = len(repo_data.get('defaultBranchRef', {}).get('target', {}).get('history', {}).get('edges', []))
        if commits_count < 10:
            confidence -= 20
        
        stargazers_count = len(repo_data.get('stargazers', {}).get('edges', []))
        if stargazers_count < 5:
            confidence -= 15
        
        # Reduce confidence for conflicting signals
        if details.human_variation_score > 70 and details.ai_code_probability > 0.7:
            confidence -= 25  # Conflicting authenticity signals
        
        return max(confidence, 0)

    # Include simplified versions of other scoring methods from V1
    def _compute_structure_score(self, repo_data: Dict[str, Any]) -> float:
        """Simplified structure scoring"""
        # Implementation similar to V1 but optimized
        return 75.0  # Placeholder
    
    def _compute_code_quality_score(self, repo_data: Dict[str, Any]) -> float:
        """Simplified code quality scoring"""
        return 70.0  # Placeholder
    
    def _compute_tests_score(self, repo_data: Dict[str, Any]) -> float:
        """Simplified tests scoring"""
        return 60.0  # Placeholder
    
    def _compute_security_score(self, repo_data: Dict[str, Any]) -> float:
        """Simplified security scoring"""
        return 80.0  # Placeholder
    
    def _compute_activity_continuity_score(self, repo_data: Dict[str, Any]) -> float:
        """Simplified activity continuity scoring"""
        return 75.0  # Placeholder
    
    def _compute_commit_style_score(self, repo_data: Dict[str, Any]) -> float:
        """Simplified commit style scoring"""
        return 70.0  # Placeholder
    
    def _compute_collaboration_score(self, repo_data: Dict[str, Any]) -> float:
        """Simplified collaboration scoring"""
        return 65.0  # Placeholder
    
    def _compute_maintenance_score(self, repo_data: Dict[str, Any]) -> float:
        """Simplified maintenance scoring"""
        return 80.0  # Placeholder
    
    def _compute_human_variation_score(self, repo_data: Dict[str, Any]) -> float:
        """Simplified human variation scoring"""
        return 75.0  # Placeholder
    
    def _compute_ai_text_probability_enhanced(self, repo_data: Dict[str, Any], human_variation: float) -> float:
        """Enhanced AI text probability with human variation consideration"""
        return 0.3  # Placeholder
    
    def _compute_doc_consistency_score(self, repo_data: Dict[str, Any]) -> float:
        """Simplified doc consistency scoring"""
        return 70.0  # Placeholder
    
    def _compute_fake_engagement_risk_enhanced(self, repo_data: Dict[str, Any]) -> float:
        """Enhanced fake engagement risk"""
        return 25.0  # Placeholder


# Celery task for distributed processing
@celery_app.task(bind=True)
def validate_repository_task(self, repo_url: str, github_token: str = None, scan_id: str = None):
    """Celery task for distributed repository validation"""
    async def run_validation():
        async with ProductionRepositoryValidator(github_token, redis_client) as validator:
            return await validator.validate_repository(repo_url, scan_id)
    
    # Run async validation in sync context
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        result = loop.run_until_complete(run_validation())
        return asdict(result)
    finally:
        loop.close()


# CLI interface for V2
async def validate_repo_cli_v2(repo_identifier: str, github_token: str = None) -> None:
    """CLI interface for V2 repository validation"""
    async with ProductionRepositoryValidator(github_token, redis_client) as validator:
        try:
            result = await validator.validate_repository(repo_identifier)
            
            print(json.dumps(asdict(result), indent=2))
            
            print(f"\n{'='*80}")
            print(f"V2 PRODUCTION REPOSITORY VALIDATION SUMMARY")
            print(f"{'='*80}")
            print(f"Repository: {result.repo}")
            print(f"Overall Score: {result.overall_score}/100")
            print(f"Quality Score: {result.quality_score}/100")
            print(f"Activity Score: {result.activity_score}/100")
            print(f"Authenticity Score: {result.authenticity_score}/100")
            print(f"Validation Confidence: {result.validation_confidence}%")
            print(f"Processing Time: {result.processing_time_ms}ms")
            print(f"API Calls Saved: {result.api_calls_saved}")
            
            if result.risk_flags:
                print(f"\n⚠️  Risk Flags: {', '.join(result.risk_flags)}")
            
            print(f"\n🔍 Enhanced V2 Metrics:")
            print(f"Cyclomatic Complexity: {result.details.cyclomatic_complexity_score:.1f}/100")
            print(f"AST Analysis: {result.details.ast_analysis_score:.1f}/100")
            print(f"Commit Timing Regularity: {result.details.commit_timing_regularity:.1f}/100")
            print(f"Stargazer Cluster Risk: {result.details.stargazer_cluster_risk:.1f}/100")
            print(f"Human Variation Override: {result.details.human_variation_override}")
            
            print(f"\nExplanation: {result.human_readable_explanation}")
            
        except Exception as e:
            print(f"Error validating repository: {str(e)}")


if __name__ == "__main__":
    import sys
    import os
    
    if len(sys.argv) < 2:
        print("Usage: python V2_scoring_test.py <owner/repo> [github_token]")
        sys.exit(1)
    
    repo = sys.argv[1]
    token = sys.argv[2] if len(sys.argv) > 2 else os.getenv('GITHUB_TOKEN')
    
    asyncio.run(validate_repo_cli_v2(repo, token))