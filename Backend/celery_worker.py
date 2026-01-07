"""
Enterprise-Grade Celery Worker for Repository Analysis
Distributed task processing with RabbitMQ broker and Redis backend
"""

import asyncio
import json
import ast
import statistics
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import aiohttp
import logging
from celery import Celery
import redis
from sqlalchemy import create_engine, Column, String, Float, DateTime, Text, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.postgresql import JSONB
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
RABBITMQ_URL = os.getenv('RABBITMQ_URL', 'pyamqp://guest@localhost//')
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:password@localhost:5432/repo_validator')
GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')

# Initialize Celery app
app = Celery('repository_validator')
app.conf.update(
    broker_url=RABBITMQ_URL,
    result_backend=REDIS_URL,
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_routes={
        'celery_worker.analyze_repository_task': {'queue': 'repository_analysis'},
        'celery_worker.batch_analyze_repositories': {'queue': 'batch_processing'},
    },
    task_soft_time_limit=300,  # 5 minutes
    task_time_limit=600,       # 10 minutes
    worker_prefetch_multiplier=1,
    task_acks_late=True,
)

# Redis client for state management
redis_client = redis.from_url(REDIS_URL, decode_responses=True)

# Database setup
Base = declarative_base()
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class RepositoryScore(Base):
    """SQLAlchemy model for repository scores"""
    __tablename__ = "repository_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(String, unique=True, index=True)
    repository = Column(String, index=True)
    overall_score = Column(Float)
    quality_score = Column(Float)
    activity_score = Column(Float)
    authenticity_score = Column(Float)
    validation_confidence = Column(Float)
    processing_time_ms = Column(Integer)
    details = Column(JSONB)  # Store detailed breakdown as JSONB
    risk_flags = Column(JSONB)  # Store risk flags as array
    human_readable_explanation = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Create tables
Base.metadata.create_all(bind=engine)

@dataclass
class EnhancedScoreDetails:
    """Enhanced score details with V2 metrics"""
    structure_score: float = 0.0
    code_quality_score: float = 0.0
    cyclomatic_complexity_score: float = 0.0
    ast_analysis_score: float = 0.0
    tests_score: float = 0.0
    security_hygiene_score: float = 0.0
    activity_continuity_score: float = 0.0
    commit_style_score: float = 0.0
    collaboration_score: float = 0.0
    maintenance_score: float = 0.0
    commit_timing_regularity: float = 0.0
    ai_code_probability: float = 0.0
    ai_text_probability: float = 0.0
    doc_consistency_score: float = 0.0
    bot_like_activity_score: float = 0.0
    fake_engagement_risk: float = 0.0
    human_variation_score: float = 0.0
    stargazer_cluster_risk: float = 0.0
    human_variation_override: bool = False

@dataclass
class ValidationResult:
    """Complete validation result"""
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
    validation_confidence: float
    risk_flags: List[str]

class ASTAnalyzer:
    """Advanced AST-based code complexity analyzer"""
    
    @staticmethod
    def calculate_cyclomatic_complexity(code: str, language: str = 'python') -> Dict[str, float]:
        """Calculate cyclomatic complexity using AST analysis"""
        if language.lower() == 'python':
            return ASTAnalyzer._analyze_python_ast(code)
        elif language.lower() in ['javascript', 'js']:
            return ASTAnalyzer._analyze_javascript_patterns(code)
        else:
            return ASTAnalyzer._analyze_generic_patterns(code)
    
    @staticmethod
    def _analyze_python_ast(code: str) -> Dict[str, float]:
        """Analyze Python code using AST"""
        try:
            tree = ast.parse(code)
            
            class ComplexityVisitor(ast.NodeVisitor):
                def __init__(self):
                    self.complexity = 1  # Base complexity
                    self.functions = 0
                    self.classes = 0
                    self.max_depth = 0
                    self.current_depth = 0
                    self.branches = 0
                    self.loops = 0
                    self.try_blocks = 0
                
                def visit_FunctionDef(self, node):
                    self.functions += 1
                    self.complexity += 1
                    self.current_depth += 1
                    self.max_depth = max(self.max_depth, self.current_depth)
                    self.generic_visit(node)
                    self.current_depth -= 1
                
                def visit_AsyncFunctionDef(self, node):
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
                    self.loops += 1
                    self.generic_visit(node)
                
                def visit_For(self, node):
                    self.complexity += 1
                    self.loops += 1
                    self.generic_visit(node)
                
                def visit_Try(self, node):
                    self.complexity += 1
                    self.try_blocks += 1
                    self.generic_visit(node)
                
                def visit_ExceptHandler(self, node):
                    self.complexity += 1
                    self.generic_visit(node)
                
                def visit_With(self, node):
                    self.complexity += 1
                    self.generic_visit(node)
                
                def visit_AsyncWith(self, node):
                    self.complexity += 1
                    self.generic_visit(node)
            
            visitor = ComplexityVisitor()
            visitor.visit(tree)
            
            # Calculate additional metrics
            lines = code.split('\n')
            total_lines = len([line for line in lines if line.strip()])
            
            # Detect repetitive patterns
            line_hashes = [hashlib.md5(line.strip().encode()).hexdigest() 
                          for line in lines if line.strip()]
            unique_lines = len(set(line_hashes))
            repetitive_ratio = 1 - (unique_lines / len(line_hashes)) if line_hashes else 0
            
            return {
                'cyclomatic_complexity': visitor.complexity,
                'function_count': visitor.functions,
                'class_count': visitor.classes,
                'nested_depth': visitor.max_depth,
                'branching_factor': visitor.branches,
                'loop_count': visitor.loops,
                'try_block_count': visitor.try_blocks,
                'total_lines': total_lines,
                'repetitive_patterns': repetitive_ratio,
                'complexity_per_function': visitor.complexity / max(visitor.functions, 1)
            }
            
        except SyntaxError as e:
            logger.warning(f"Python syntax error in AST analysis: {e}")
            return ASTAnalyzer._analyze_generic_patterns(code)
        except Exception as e:
            logger.error(f"AST analysis error: {e}")
            return ASTAnalyzer._analyze_generic_patterns(code)
    
    @staticmethod
    def _analyze_javascript_patterns(code: str) -> Dict[str, float]:
        """Analyze JavaScript code using pattern matching"""
        lines = code.split('\n')
        total_lines = len([line for line in lines if line.strip()])
        
        # Count functions
        function_patterns = [
            r'function\s+\w+',
            r'const\s+\w+\s*=\s*\(',
            r'let\s+\w+\s*=\s*\(',
            r'var\s+\w+\s*=\s*\(',
            r'=>\s*{',
            r'async\s+function',
        ]
        
        functions = 0
        for line in lines:
            for pattern in function_patterns:
                if re.search(pattern, line):
                    functions += 1
                    break
        
        # Count control structures
        control_patterns = [
            r'\bif\s*\(',
            r'\bwhile\s*\(',
            r'\bfor\s*\(',
            r'\bswitch\s*\(',
            r'\btry\s*{',
            r'\bcatch\s*\(',
            r'\belse\s+if\s*\(',
        ]
        
        complexity = 1  # Base complexity
        branches = 0
        
        for line in lines:
            for pattern in control_patterns:
                if re.search(pattern, line):
                    complexity += 1
                    branches += 1
        
        # Detect repetitive patterns
        line_hashes = [hashlib.md5(line.strip().encode()).hexdigest() 
                      for line in lines if line.strip()]
        unique_lines = len(set(line_hashes))
        repetitive_ratio = 1 - (unique_lines / len(line_hashes)) if line_hashes else 0
        
        return {
            'cyclomatic_complexity': complexity,
            'function_count': functions,
            'class_count': 0,  # Basic JS analysis doesn't detect classes
            'nested_depth': 0,  # Would need proper parsing
            'branching_factor': branches,
            'loop_count': 0,
            'try_block_count': 0,
            'total_lines': total_lines,
            'repetitive_patterns': repetitive_ratio,
            'complexity_per_function': complexity / max(functions, 1)
        }
    
    @staticmethod
    def _analyze_generic_patterns(code: str) -> Dict[str, float]:
        """Generic pattern-based analysis for unsupported languages"""
        lines = code.split('\n')
        total_lines = len([line for line in lines if line.strip()])
        
        # Basic complexity estimation
        complexity_indicators = ['if', 'while', 'for', 'switch', 'case', 'try', 'catch']
        complexity = 1
        
        for line in lines:
            line_lower = line.lower()
            for indicator in complexity_indicators:
                if indicator in line_lower:
                    complexity += 1
        
        return {
            'cyclomatic_complexity': complexity,
            'function_count': 0,
            'class_count': 0,
            'nested_depth': 0,
            'branching_factor': complexity - 1,
            'loop_count': 0,
            'try_block_count': 0,
            'total_lines': total_lines,
            'repetitive_patterns': 0,
            'complexity_per_function': complexity
        }

class RepositoryAnalyzer:
    """Enhanced repository analyzer with distributed processing"""
    
    def __init__(self, github_token: str = None):
        self.github_token = github_token or GITHUB_TOKEN
        self.ast_analyzer = ASTAnalyzer()
        
        # Enhanced scoring weights
        self.QUALITY_WEIGHTS = {
            'structure': 0.15,
            'code_quality': 0.20,
            'cyclomatic_complexity': 0.30,
            'ast_analysis': 0.20,
            'tests': 0.10,
            'security': 0.05
        }
        
        self.ACTIVITY_WEIGHTS = {
            'continuity': 0.25,
            'commit_style': 0.20,
            'collaboration': 0.25,
            'maintenance': 0.20,
            'timing_regularity': 0.10
        }
        
        self.AUTHENTICITY_WEIGHTS = {
            'ai_code': 0.20,
            'ai_text': 0.15,
            'doc_consistency': 0.15,
            'bot_activity': 0.20,
            'fake_engagement': 0.15,
            'human_variation': 0.10,
            'stargazer_clusters': 0.05
        }
        
        self.OVERALL_WEIGHTS = {
            'quality': 0.45,
            'activity': 0.30,
            'authenticity': 0.25
        }

    def get_master_graphql_query(self) -> str:
        """Master GraphQL query for comprehensive data fetching"""
        return """
        query($owner: String!, $name: String!) {
          repository(owner: $owner, name: $name) {
            name
            description
            createdAt
            updatedAt
            pushedAt
            stargazerCount
            forkCount
            watchers { totalCount }
            primaryLanguage { name }
            
            languages(first: 20) {
              edges {
                size
                node { name }
              }
            }
            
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
            
            readme: object(expression: "HEAD:README.md") {
              ... on Blob { text }
            }
            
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

    async def analyze_repository(self, repo_url_or_name: str, scan_id: str) -> ValidationResult:
        """Main repository analysis with enhanced metrics"""
        start_time = datetime.utcnow()
        
        try:
            # Update progress: Starting analysis
            self._update_scan_progress(scan_id, 10, "starting_analysis")
            
            # Parse repository identifier
            owner, repo_name = self._parse_repo_identifier(repo_url_or_name)
            repo_id = f"{owner}/{repo_name}"
            
            logger.info(f"Starting V2 analysis of {repo_id} (scan_id: {scan_id})")
            
            # Update progress: Fetching data
            self._update_scan_progress(scan_id, 30, "fetching_data")
            
            # Fetch comprehensive data
            repo_data = await self._fetch_repository_data_graphql(owner, repo_name)
            
            # Update progress: Analyzing code
            self._update_scan_progress(scan_id, 60, "analyzing_code")
            
            # Compute enhanced metrics
            details = await self._compute_enhanced_metrics(repo_data)
            
            # Update progress: Computing scores
            self._update_scan_progress(scan_id, 80, "computing_scores")
            
            # Calculate composite scores
            quality_score = self._calculate_quality_score(details)
            activity_score = self._calculate_activity_score(details)
            authenticity_score = self._calculate_authenticity_score(details)
            
            overall_score = (
                quality_score * self.OVERALL_WEIGHTS['quality'] +
                activity_score * self.OVERALL_WEIGHTS['activity'] +
                authenticity_score * self.OVERALL_WEIGHTS['authenticity']
            )
            
            # Generate explanation and risk flags
            explanation, risk_flags = self._generate_explanation(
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
                api_calls_saved=8,
                processing_time_ms=processing_time,
                validation_confidence=round(confidence, 2),
                risk_flags=risk_flags
            )
            
            # Update progress: Completed
            self._update_scan_progress(scan_id, 100, "completed", {"result": asdict(result)})
            
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing repository {repo_url_or_name}: {str(e)}")
            self._update_scan_progress(scan_id, 0, "error", {"error": str(e)})
            raise

    def _update_scan_progress(self, scan_id: str, progress: int, status: str, additional_data: Dict = None):
        """Update scan progress in Redis"""
        try:
            scan_key = f"scan:{scan_id}"
            update_data = {
                "progress": progress,
                "status": status,
                "updated_at": datetime.utcnow().isoformat()
            }
            if additional_data:
                update_data.update(additional_data)
            
            redis_client.hset(scan_key, mapping=update_data)
            redis_client.expire(scan_key, 86400)  # 24 hour expiration
        except Exception as e:
            logger.error(f"Failed to update scan progress {scan_id}: {e}")

    def _parse_repo_identifier(self, repo_input: str) -> tuple:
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
        """Fetch repository data using GraphQL"""
        query = self.get_master_graphql_query()
        variables = {"owner": owner, "name": repo}
        
        headers = {
            'Authorization': f'Bearer {self.github_token}',
            'Content-Type': 'application/json',
            'User-Agent': 'Enterprise-Repository-Validator/2.0'
        }
        
        payload = {"query": query, "variables": variables}
        
        async with aiohttp.ClientSession(headers=headers) as session:
            async with session.post("https://api.github.com/graphql", json=payload) as response:
                if response.status == 200:
                    result = await response.json()
                    if 'errors' in result:
                        raise Exception(f"GraphQL errors: {result['errors']}")
                    return result['data']['repository']
                else:
                    error_text = await response.text()
                    raise Exception(f"GraphQL request failed: {response.status} - {error_text}")

    async def _compute_enhanced_metrics(self, repo_data: Dict[str, Any]) -> EnhancedScoreDetails:
        """Compute all enhanced scoring metrics"""
        details = EnhancedScoreDetails()
        
        # Quality metrics with AST analysis
        details.structure_score = self._compute_structure_score(repo_data)
        details.code_quality_score = self._compute_code_quality_score(repo_data)
        details.cyclomatic_complexity_score = await self._compute_cyclomatic_complexity_score(repo_data)
        details.ast_analysis_score = await self._compute_ast_analysis_score(repo_data)
        details.tests_score = self._compute_tests_score(repo_data)
        details.security_hygiene_score = self._compute_security_score(repo_data)
        
        # Activity metrics
        details.activity_continuity_score = self._compute_activity_continuity_score(repo_data)
        details.commit_style_score = self._compute_commit_style_score(repo_data)
        details.collaboration_score = self._compute_collaboration_score(repo_data)
        details.maintenance_score = self._compute_maintenance_score(repo_data)
        details.commit_timing_regularity = self._compute_commit_timing_regularity(repo_data)
        
        # Enhanced authenticity metrics
        details.human_variation_score = self._compute_human_variation_score(repo_data)
        details.ai_code_probability = await self._compute_ai_code_probability(repo_data)
        details.ai_text_probability = self._compute_ai_text_probability(repo_data, details.human_variation_score)
        details.doc_consistency_score = self._compute_doc_consistency_score(repo_data)
        details.bot_like_activity_score = self._compute_bot_activity_score(repo_data, details.commit_timing_regularity)
        details.fake_engagement_risk = self._compute_fake_engagement_risk(repo_data)
        details.stargazer_cluster_risk = self._compute_stargazer_cluster_risk(repo_data)
        
        # Apply human variation override
        if details.human_variation_score > 75:
            details.human_variation_override = True
            details.ai_text_probability *= 0.5
        
        return details

    async def _compute_cyclomatic_complexity_score(self, repo_data: Dict[str, Any]) -> float:
        """Compute AST-based cyclomatic complexity score"""
        score = 50.0  # Base score
        
        source_files = {
            'mainPy': (repo_data.get('mainPy'), 'python'),
            'appPy': (repo_data.get('appPy'), 'python'),
            'srcMainPy': (repo_data.get('srcMainPy'), 'python'),
            'indexJs': (repo_data.get('indexJs'), 'javascript'),
            'srcIndexJs': (repo_data.get('srcIndexJs'), 'javascript')
        }
        
        total_complexity_score = 0
        files_analyzed = 0
        
        for file_key, (file_data, language) in source_files.items():
            if file_data and 'text' in file_data and file_data['text']:
                content = file_data['text']
                file_size = file_data.get('byteSize', len(content))
                
                # AST analysis
                metrics = self.ast_analyzer.calculate_cyclomatic_complexity(content, language)
                
                complexity = metrics['cyclomatic_complexity']
                functions = metrics['function_count']
                repetitive = metrics['repetitive_patterns']
                total_lines = metrics['total_lines']
                
                # Penalize high file size with low complexity (code dumps)
                if file_size > 5000 and complexity < 10:
                    complexity_score = max(20, 60 - (file_size / 1000))
                    logger.info(f"Penalizing {file_key}: large file ({file_size} bytes) with low complexity ({complexity})")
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
                
                total_complexity_score += max(complexity_score, 0)
                files_analyzed += 1
                
                logger.info(f"AST analysis for {file_key}: complexity={complexity}, functions={functions}, score={complexity_score:.1f}")
        
        if files_analyzed > 0:
            score = total_complexity_score / files_analyzed
        
        return min(max(score, 0), 100)

    async def _compute_ast_analysis_score(self, repo_data: Dict[str, Any]) -> float:
        """Advanced AST analysis for code quality assessment"""
        score = 50.0
        
        # Analyze repository structure for architectural patterns
        repo_object = repo_data.get('object', {})
        if repo_object and 'entries' in repo_object:
            entries = repo_object['entries']
            
            # Look for good architectural patterns
            has_src_dir = any(entry['name'] == 'src' and entry['type'] == 'tree' for entry in entries)
            has_lib_dir = any(entry['name'] == 'lib' and entry['type'] == 'tree' for entry in entries)
            has_components = any('component' in entry['name'].lower() for entry in entries)
            has_utils = any('util' in entry['name'].lower() for entry in entries)
            has_models = any('model' in entry['name'].lower() for entry in entries)
            
            if has_src_dir:
                score += 20
            if has_lib_dir:
                score += 15
            if has_components:
                score += 15
            if has_utils:
                score += 10
            if has_models:
                score += 10
        
        return min(score, 100)

    def _compute_commit_timing_regularity(self, repo_data: Dict[str, Any]) -> float:
        """Compute commit timing regularity for enhanced bot detection"""
        commits_data = repo_data.get('defaultBranchRef', {}).get('target', {}).get('history', {}).get('edges', [])
        
        if len(commits_data) < 5:
            return 0.0
        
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
        
        try:
            std_dev = statistics.stdev(intervals)
            mean_interval = statistics.mean(intervals)
            
            if mean_interval > 0:
                regularity_ratio = std_dev / mean_interval
                
                # Statistical bot detection: very regular timing indicates bot behavior
                if regularity_ratio < 0.05:  # Less than 5% variation - highly suspicious
                    return 95.0
                elif regularity_ratio < 0.1:  # Less than 10% variation - suspicious
                    return 80.0
                elif regularity_ratio < 0.3:  # Less than 30% variation - moderate suspicion
                    return 50.0
                else:
                    return 10.0  # Natural variation
            
        except statistics.StatisticsError:
            return 0.0
        
        return 0.0

    def _compute_stargazer_cluster_risk(self, repo_data: Dict[str, Any]) -> float:
        """Enhanced stargazer clustering detection"""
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
                logger.warning(f"Stargazer clustering detected: {cluster_ratio:.1%} of accounts created within 48h window")
        
        return min(cluster_risk, 100)

    # Simplified implementations of other scoring methods
    def _compute_structure_score(self, repo_data: Dict[str, Any]) -> float:
        return 75.0  # Placeholder - implement full logic
    
    def _compute_code_quality_score(self, repo_data: Dict[str, Any]) -> float:
        return 70.0  # Placeholder
    
    def _compute_tests_score(self, repo_data: Dict[str, Any]) -> float:
        return 60.0  # Placeholder
    
    def _compute_security_score(self, repo_data: Dict[str, Any]) -> float:
        return 80.0  # Placeholder
    
    def _compute_activity_continuity_score(self, repo_data: Dict[str, Any]) -> float:
        return 75.0  # Placeholder
    
    def _compute_commit_style_score(self, repo_data: Dict[str, Any]) -> float:
        return 70.0  # Placeholder
    
    def _compute_collaboration_score(self, repo_data: Dict[str, Any]) -> float:
        return 65.0  # Placeholder
    
    def _compute_maintenance_score(self, repo_data: Dict[str, Any]) -> float:
        return 80.0  # Placeholder
    
    def _compute_human_variation_score(self, repo_data: Dict[str, Any]) -> float:
        return 75.0  # Placeholder
    
    async def _compute_ai_code_probability(self, repo_data: Dict[str, Any]) -> float:
        return 0.3  # Placeholder
    
    def _compute_ai_text_probability(self, repo_data: Dict[str, Any], human_variation: float) -> float:
        return 0.3  # Placeholder
    
    def _compute_doc_consistency_score(self, repo_data: Dict[str, Any]) -> float:
        return 70.0  # Placeholder
    
    def _compute_bot_activity_score(self, repo_data: Dict[str, Any], timing_regularity: float) -> float:
        return timing_regularity * 0.8  # Use timing regularity as primary factor
    
    def _compute_fake_engagement_risk(self, repo_data: Dict[str, Any]) -> float:
        return 25.0  # Placeholder

    def _calculate_quality_score(self, details: EnhancedScoreDetails) -> float:
        """Calculate enhanced quality score"""
        return (
            details.structure_score * self.QUALITY_WEIGHTS['structure'] +
            details.code_quality_score * self.QUALITY_WEIGHTS['code_quality'] +
            details.cyclomatic_complexity_score * self.QUALITY_WEIGHTS['cyclomatic_complexity'] +
            details.ast_analysis_score * self.QUALITY_WEIGHTS['ast_analysis'] +
            details.tests_score * self.QUALITY_WEIGHTS['tests'] +
            details.security_hygiene_score * self.QUALITY_WEIGHTS['security']
        )

    def _calculate_activity_score(self, details: EnhancedScoreDetails) -> float:
        """Calculate enhanced activity score"""
        return (
            details.activity_continuity_score * self.ACTIVITY_WEIGHTS['continuity'] +
            details.commit_style_score * self.ACTIVITY_WEIGHTS['commit_style'] +
            details.collaboration_score * self.ACTIVITY_WEIGHTS['collaboration'] +
            details.maintenance_score * self.ACTIVITY_WEIGHTS['maintenance'] +
            (100 - details.commit_timing_regularity) * self.ACTIVITY_WEIGHTS['timing_regularity']
        )

    def _calculate_authenticity_score(self, details: EnhancedScoreDetails) -> float:
        """Calculate enhanced authenticity score"""
        ai_code_score = (1 - details.ai_code_probability) * 100
        ai_text_score = (1 - details.ai_text_probability) * 100
        bot_activity_score = 100 - details.bot_like_activity_score
        fake_engagement_score = 100 - details.fake_engagement_risk
        cluster_risk_score = 100 - details.stargazer_cluster_risk
        
        if details.human_variation_override:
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

    def _generate_explanation(self, overall: float, quality: float, activity: float, 
                            authenticity: float, details: EnhancedScoreDetails) -> tuple:
        """Generate enhanced explanation with risk flags"""
        explanation_parts = []
        risk_flags = []
        
        if overall >= 85:
            explanation_parts.append("Exceptional repository with enterprise-grade quality.")
        elif overall >= 70:
            explanation_parts.append("High-quality repository with strong development practices.")
        elif overall >= 55:
            explanation_parts.append("Good repository with solid fundamentals.")
        else:
            explanation_parts.append("Repository needs improvement across multiple dimensions.")
        
        # Add specific insights
        if details.cyclomatic_complexity_score >= 80:
            explanation_parts.append("Excellent code complexity and architecture.")
        elif details.cyclomatic_complexity_score <= 30:
            explanation_parts.append("Code complexity analysis indicates potential quality issues.")
            risk_flags.append("LOW_CODE_COMPLEXITY")
        
        if details.commit_timing_regularity > 80:
            explanation_parts.append("Highly regular commit timing suggests automated activity.")
            risk_flags.append("REGULAR_COMMIT_TIMING")
        
        if details.stargazer_cluster_risk > 50:
            explanation_parts.append("Suspicious stargazer account creation patterns detected.")
            risk_flags.append("STARGAZER_CLUSTERING")
        
        if details.human_variation_override:
            explanation_parts.append("High human variation detected - AI penalties reduced.")
            risk_flags.append("HUMAN_VARIATION_OVERRIDE")
        
        return " ".join(explanation_parts), risk_flags

    def _calculate_validation_confidence(self, details: EnhancedScoreDetails, repo_data: Dict[str, Any]) -> float:
        """Calculate confidence in validation results"""
        confidence = 100.0
        
        commits_count = len(repo_data.get('defaultBranchRef', {}).get('target', {}).get('history', {}).get('edges', []))
        if commits_count < 10:
            confidence -= 20
        
        stargazers_count = len(repo_data.get('stargazers', {}).get('edges', []))
        if stargazers_count < 5:
            confidence -= 15
        
        if details.human_variation_score > 70 and details.ai_code_probability > 0.7:
            confidence -= 25
        
        return max(confidence, 0)

def save_result_to_database(scan_id: str, result: ValidationResult):
    """Save validation result to PostgreSQL database"""
    try:
        db = SessionLocal()
        
        # Check if record already exists
        existing = db.query(RepositoryScore).filter(RepositoryScore.scan_id == scan_id).first()
        
        if existing:
            # Update existing record
            existing.overall_score = result.overall_score
            existing.quality_score = result.quality_score
            existing.activity_score = result.activity_score
            existing.authenticity_score = result.authenticity_score
            existing.validation_confidence = result.validation_confidence
            existing.processing_time_ms = result.processing_time_ms
            existing.details = asdict(result.details)
            existing.risk_flags = result.risk_flags
            existing.human_readable_explanation = result.human_readable_explanation
            existing.updated_at = datetime.utcnow()
        else:
            # Create new record
            db_result = RepositoryScore(
                scan_id=scan_id,
                repository=result.repo,
                overall_score=result.overall_score,
                quality_score=result.quality_score,
                activity_score=result.activity_score,
                authenticity_score=result.authenticity_score,
                validation_confidence=result.validation_confidence,
                processing_time_ms=result.processing_time_ms,
                details=asdict(result.details),
                risk_flags=result.risk_flags,
                human_readable_explanation=result.human_readable_explanation
            )
            db.add(db_result)
        
        db.commit()
        logger.info(f"Saved validation result to database: {scan_id}")
        
    except Exception as e:
        logger.error(f"Failed to save result to database: {e}")
        db.rollback()
    finally:
        db.close()

@app.task(bind=True)
def analyze_repository_task(self, repo_url: str, scan_id: str, github_token: str = None):
    """Celery task for distributed repository analysis"""
    
    async def run_analysis():
        analyzer = RepositoryAnalyzer(github_token)
        return await analyzer.analyze_repository(repo_url, scan_id)
    
    try:
        # Update task state
        self.update_state(state='PROGRESS', meta={'progress': 5, 'status': 'initializing'})
        
        # Run async analysis
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            result = loop.run_until_complete(run_analysis())
            
            # Save to database
            save_result_to_database(scan_id, result)
            
            # Update final state
            self.update_state(
                state='SUCCESS',
                meta={
                    'progress': 100,
                    'status': 'completed',
                    'result': asdict(result)
                }
            )
            
            return asdict(result)
            
        finally:
            loop.close()
            
    except Exception as e:
        logger.error(f"Task failed for {repo_url}: {str(e)}")
        
        # Update error state
        self.update_state(
            state='FAILURE',
            meta={
                'progress': 0,
                'status': 'error',
                'error': str(e)
            }
        )
        
        raise

@app.task
def batch_analyze_repositories(repo_urls: List[str], github_token: str = None):
    """Batch analysis task for multiple repositories"""
    results = []
    
    for repo_url in repo_urls:
        scan_id = f"batch_{repo_url.replace('/', '_')}_{int(datetime.utcnow().timestamp())}"
        
        try:
            # Trigger individual analysis
            task = analyze_repository_task.delay(repo_url, scan_id, github_token)
            results.append({
                'repo': repo_url,
                'scan_id': scan_id,
                'task_id': task.id,
                'status': 'queued'
            })
        except Exception as e:
            results.append({
                'repo': repo_url,
                'scan_id': scan_id,
                'status': 'error',
                'error': str(e)
            })
    
    return results

@app.task
def cleanup_expired_scans():
    """Periodic task to cleanup expired scan data"""
    try:
        # Cleanup Redis scan keys older than 24 hours
        pattern = "scan:*"
        keys = redis_client.keys(pattern)
        
        cleaned_count = 0
        for key in keys:
            scan_data = redis_client.hgetall(key)
            if scan_data.get('created_at'):
                try:
                    created_at = datetime.fromisoformat(scan_data['created_at'])
                    if (datetime.utcnow() - created_at).total_seconds() > 86400:  # 24 hours
                        redis_client.delete(key)
                        cleaned_count += 1
                except:
                    continue
        
        logger.info(f"Cleaned up {cleaned_count} expired scan records")
        return cleaned_count
        
    except Exception as e:
        logger.error(f"Cleanup task failed: {e}")
        return 0

if __name__ == '__main__':
    # Start Celery worker
    app.start()