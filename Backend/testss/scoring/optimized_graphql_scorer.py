"""
Optimized GitHub Repository Scoring System using GraphQL API (v4)
Performance-optimized with single-query fetching and enhanced logic
"""

import asyncio
import json
import re
import statistics
import base64
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
import aiohttp
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ScoreDetails:
    """Detailed breakdown of all scoring metrics"""
    # Quality metrics
    structure_score: float = 0.0
    code_quality_score: float = 0.0
    complexity_score: float = 0.0  # New: Logic-to-Boilerplate Ratio
    tests_score: float = 0.0
    security_hygiene_score: float = 0.0
    
    # Activity metrics
    activity_continuity_score: float = 0.0
    commit_style_score: float = 0.0
    collaboration_score: float = 0.0
    maintenance_score: float = 0.0
    
    # AI/Authenticity metrics (Enhanced)
    ai_code_probability: float = 0.0
    ai_text_probability: float = 0.0
    doc_consistency_score: float = 0.0
    bot_like_activity_score: float = 0.0
    fake_engagement_risk: float = 0.0
    human_variation_score: float = 0.0  # New: Human-like commit variation

@dataclass
class RepoScore:
    """Complete repository scoring result"""
    repo: str
    overall_score: float
    quality_score: float
    activity_score: float
    authenticity_score: float
    details: ScoreDetails
    human_readable_explanation: str
    timestamp: str
    api_calls_saved: int  # Track optimization benefit

class OptimizedGitHubAnalyzer:
    """Optimized GitHub repository analyzer using GraphQL API"""
    
    def __init__(self, github_token: Optional[str] = None):
        self.github_token = github_token
        self.session = None
        
        # Scoring weights (configurable)
        self.QUALITY_WEIGHTS = {
            'structure': 0.20,
            'code_quality': 0.25,
            'complexity': 0.25,  # New complexity scoring
            'tests': 0.20,
            'security': 0.10
        }
        
        self.ACTIVITY_WEIGHTS = {
            'continuity': 0.30,
            'commit_style': 0.25,
            'collaboration': 0.25,
            'maintenance': 0.20
        }
        
        self.AUTHENTICITY_WEIGHTS = {
            'ai_code': 0.20,
            'ai_text': 0.20,
            'doc_consistency': 0.20,
            'bot_activity': 0.15,
            'fake_engagement': 0.15,
            'human_variation': 0.10  # New human variation factor
        }
        
        # Overall score weights
        self.OVERALL_WEIGHTS = {
            'quality': 0.40,
            'activity': 0.35,
            'authenticity': 0.25
        }

    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(
            headers={
                'Authorization': f'Bearer {self.github_token}' if self.github_token else None,
                'Content-Type': 'application/json',
                'User-Agent': 'GitHub-Repo-Analyzer-GraphQL/2.0'
            }
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()

    async def analyze_repository(self, repo_url_or_name: str) -> RepoScore:
        """Main entry point for repository analysis"""
        try:
            # Parse repository identifier
            owner, repo_name = self._parse_repo_identifier(repo_url_or_name)
            repo_id = f"{owner}/{repo_name}"
            
            logger.info(f"Starting optimized GraphQL analysis of {repo_id}")
            
            # Single GraphQL query to fetch all data
            repo_data = await self._fetch_repository_data_graphql(owner, repo_name)
            
            # Compute all metrics
            details = await self._compute_all_metrics(repo_data)
            
            # Calculate composite scores
            quality_score = self._calculate_quality_score(details)
            activity_score = self._calculate_activity_score(details)
            authenticity_score = self._calculate_authenticity_score(details)
            
            # Calculate overall score
            overall_score = (
                quality_score * self.OVERALL_WEIGHTS['quality'] +
                activity_score * self.OVERALL_WEIGHTS['activity'] +
                authenticity_score * self.OVERALL_WEIGHTS['authenticity']
            )
            
            # Generate human-readable explanation
            explanation = self._generate_explanation(
                overall_score, quality_score, activity_score, authenticity_score, details
            )
            
            return RepoScore(
                repo=repo_id,
                overall_score=round(overall_score, 1),
                quality_score=round(quality_score, 1),
                activity_score=round(activity_score, 1),
                authenticity_score=round(authenticity_score, 1),
                details=details,
                human_readable_explanation=explanation,
                timestamp=datetime.utcnow().isoformat(),
                api_calls_saved=6  # REST would need ~7 calls, GraphQL uses 1
            )
            
        except Exception as e:
            logger.error(f"Error analyzing repository {repo_url_or_name}: {str(e)}")
            raise

    def _parse_repo_identifier(self, repo_input: str) -> Tuple[str, str]:
        """Parse repository URL or owner/repo string"""
        if repo_input.startswith('https://github.com/'):
            # Extract from URL
            parts = repo_input.replace('https://github.com/', '').split('/')
            return parts[0], parts[1]
        elif '/' in repo_input:
            # Direct owner/repo format
            parts = repo_input.split('/')
            return parts[0], parts[1]
        else:
            raise ValueError("Invalid repository format. Use 'owner/repo' or GitHub URL")

    async def _fetch_repository_data_graphql(self, owner: str, repo: str) -> Dict[str, Any]:
        """Fetch comprehensive repository data using single GraphQL query"""
        
        # Comprehensive GraphQL query that replaces multiple REST calls
        query = """
        query($owner: String!, $name: String!) {
          repository(owner: $owner, name: $name) {
            # Basic repository info
            name
            description
            createdAt
            updatedAt
            pushedAt
            stargazerCount
            forkCount
            watchers {
              totalCount
            }
            primaryLanguage {
              name
            }
            
            # Languages
            languages(first: 20) {
              edges {
                size
                node {
                  name
                }
              }
            }
            
            # Repository structure and key files
            object(expression: "HEAD:") {
              ... on Tree {
                entries {
                  name
                  type
                  object {
                    ... on Blob {
                      text
                    }
                  }
                }
              }
            }
            
            # Key files content for complexity analysis
            readme: object(expression: "HEAD:README.md") {
              ... on Blob {
                text
              }
            }
            
            mainPy: object(expression: "HEAD:main.py") {
              ... on Blob {
                text
              }
            }
            
            indexJs: object(expression: "HEAD:index.js") {
              ... on Blob {
                text
              }
            }
            
            appPy: object(expression: "HEAD:app.py") {
              ... on Blob {
                text
              }
            }
            
            # Last 100 commits with detailed info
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
                          }
                        }
                      }
                    }
                  }
                }
              }
            }
            
            # Last 50 issues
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
                      followers {
                        totalCount
                      }
                    }
                  }
                }
              }
            }
            
            # Pull requests
            pullRequests(first: 50, states: [OPEN, CLOSED, MERGED], orderBy: {field: UPDATED_AT, direction: DESC}) {
              edges {
                node {
                  title
                  state
                  createdAt
                  mergedAt
                  author {
                    login
                  }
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
            
            # Stargazers with account info for bot detection
            stargazers(first: 10, orderBy: {field: STARRED_AT, direction: DESC}) {
              edges {
                node {
                  login
                  createdAt
                  followers {
                    totalCount
                  }
                }
                starredAt
              }
            }
          }
        }
        """
        
        variables = {
            "owner": owner,
            "name": repo
        }
        
        return await self._graphql_request(query, variables)

    async def _graphql_request(self, query: str, variables: Dict[str, Any]) -> Dict[str, Any]:
        """Make GraphQL request to GitHub API"""
        url = "https://api.github.com/graphql"
        
        payload = {
            "query": query,
            "variables": variables
        }
        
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

    async def _compute_all_metrics(self, repo_data: Dict[str, Any]) -> ScoreDetails:
        """Compute all scoring metrics from GraphQL data"""
        details = ScoreDetails()
        
        # Quality metrics
        details.structure_score = self._compute_structure_score(repo_data)
        details.code_quality_score = self._compute_code_quality_score(repo_data)
        details.complexity_score = self._compute_complexity_score(repo_data)  # New
        details.tests_score = self._compute_tests_score(repo_data)
        details.security_hygiene_score = self._compute_security_score(repo_data)
        
        # Activity metrics
        details.activity_continuity_score = self._compute_activity_continuity_score(repo_data)
        details.commit_style_score = self._compute_commit_style_score(repo_data)
        details.collaboration_score = self._compute_collaboration_score(repo_data)
        details.maintenance_score = self._compute_maintenance_score(repo_data)
        
        # AI/Authenticity metrics (Enhanced)
        details.human_variation_score = self._compute_human_variation_score(repo_data)  # New
        details.ai_code_probability = self._compute_ai_code_probability(repo_data)
        details.ai_text_probability = self._compute_ai_text_probability_enhanced(repo_data, details.human_variation_score)  # Enhanced
        details.doc_consistency_score = self._compute_doc_consistency_score(repo_data)
        details.bot_like_activity_score = self._compute_bot_activity_score_enhanced(repo_data)  # Enhanced
        details.fake_engagement_risk = self._compute_fake_engagement_risk_enhanced(repo_data)  # Enhanced
        
        return details

    def _compute_complexity_score(self, repo_data: Dict[str, Any]) -> float:
        """Compute Logic-to-Boilerplate Ratio from key files"""
        score = 50.0  # Base score
        
        # Get content of key files
        key_files = ['mainPy', 'indexJs', 'appPy']
        total_logic_ratio = 0.0
        files_analyzed = 0
        
        for file_key in key_files:
            file_content = repo_data.get(file_key, {})
            if file_content and 'text' in file_content:
                content = file_content['text']
                if content:
                    logic_ratio = self._calculate_logic_to_boilerplate_ratio(content)
                    total_logic_ratio += logic_ratio
                    files_analyzed += 1
        
        if files_analyzed > 0:
            avg_logic_ratio = total_logic_ratio / files_analyzed
            # Convert ratio to score (higher ratio = better score)
            score = min(avg_logic_ratio * 100, 100)
        
        return score

    def _calculate_logic_to_boilerplate_ratio(self, content: str) -> float:
        """Calculate the ratio of logical code to boilerplate"""
        lines = content.split('\n')
        total_lines = len(lines)
        
        if total_lines == 0:
            return 0.0
        
        logic_lines = 0
        boilerplate_patterns = [
            r'^\s*import\s+',  # Import statements
            r'^\s*from\s+.*import',  # From imports
            r'^\s*#',  # Comments
            r'^\s*"""',  # Docstrings
            r'^\s*\'\'\'',  # Docstrings
            r'^\s*$',  # Empty lines
            r'^\s*}?\s*$',  # Closing braces
            r'^\s*{\s*$',  # Opening braces
            r'^\s*console\.log',  # Debug statements
            r'^\s*print\(',  # Debug statements
        ]
        
        for line in lines:
            is_boilerplate = any(re.match(pattern, line) for pattern in boilerplate_patterns)
            if not is_boilerplate and line.strip():
                logic_lines += 1
        
        return logic_lines / total_lines if total_lines > 0 else 0.0

    def _compute_human_variation_score(self, repo_data: Dict[str, Any]) -> float:
        """Compute human-like variation in commit patterns"""
        commits_data = repo_data.get('defaultBranchRef', {}).get('target', {}).get('history', {}).get('edges', [])
        
        if len(commits_data) < 5:
            return 50.0  # Neutral for small repos
        
        messages = []
        for edge in commits_data:
            commit = edge['node']
            message = commit.get('message', '').strip()
            if message:
                messages.append(message)
        
        if not messages:
            return 0.0
        
        variation_score = 0.0
        
        # Message length variation
        lengths = [len(msg.split('\n')[0]) for msg in messages]  # First line only
        if len(lengths) > 1:
            length_std = statistics.stdev(lengths)
            # Higher standard deviation indicates more human-like variation
            variation_score += min(length_std * 2, 30)
        
        # Conventional commit type variation
        conventional_types = set()
        for message in messages:
            first_line = message.split('\n')[0].lower()
            for commit_type in ['feat', 'fix', 'docs', 'style', 'refactor', 'test', 'chore']:
                if first_line.startswith(commit_type):
                    conventional_types.add(commit_type)
                    break
        
        # More variety in commit types suggests human authorship
        variation_score += len(conventional_types) * 10
        
        # Message uniqueness
        unique_ratio = len(set(messages)) / len(messages)
        variation_score += unique_ratio * 40
        
        return min(variation_score, 100)

    def _compute_ai_text_probability_enhanced(self, repo_data: Dict[str, Any], human_variation_score: float) -> float:
        """Enhanced AI text detection with human variation consideration"""
        readme_content = ""
        readme_data = repo_data.get('readme', {})
        if readme_data and 'text' in readme_data:
            readme_content = readme_data['text']
        
        if not readme_content:
            return 0.5
        
        ai_signals = 0.0
        total_signals = 0.0
        
        # Standard AI detection (from original implementation)
        word_count = len(readme_content.split())
        if word_count > 100:
            if word_count > 500:
                ai_signals += 0.2
            total_signals += 0.2
        
        # AI indicators
        ai_indicators = [
            'cutting-edge', 'state-of-the-art', 'robust and scalable',
            'comprehensive solution', 'powerful tool', 'user-friendly',
            'seamless integration', 'innovative approach', 'advanced features',
            'high-performance', 'enterprise-grade', 'world-class'
        ]
        
        ai_phrase_count = sum(1 for phrase in ai_indicators if phrase.lower() in readme_content.lower())
        ai_signals += min(ai_phrase_count * 0.05, 0.3)
        total_signals += 0.3
        
        # ENHANCEMENT: Reduce AI penalty if high human variation in commits
        if human_variation_score > 70:
            # High human variation suggests real human authorship
            # Reduce AI text probability by up to 50%
            reduction_factor = min((human_variation_score - 70) / 30, 0.5)
            ai_signals *= (1 - reduction_factor)
        
        if total_signals == 0:
            return 0.5
        
        return min(ai_signals / total_signals, 1.0)

    def _compute_bot_activity_score_enhanced(self, repo_data: Dict[str, Any]) -> float:
        """Enhanced bot detection with account age analysis"""
        commits_data = repo_data.get('defaultBranchRef', {}).get('target', {}).get('history', {}).get('edges', [])
        
        if not commits_data:
            return 0.0
        
        bot_signals = 0.0
        total_signals = 0.0
        
        # Analyze commit authors
        authors_info = []
        for edge in commits_data:
            commit = edge['node']
            author = commit.get('author', {})
            user_info = author.get('user', {})
            if user_info:
                authors_info.append({
                    'login': user_info.get('login'),
                    'created_at': user_info.get('createdAt'),
                    'commit_date': commit.get('committedDate')
                })
        
        # Check for new accounts (potential bots)
        if authors_info:
            new_account_commits = 0
            for author in authors_info:
                try:
                    if author['created_at'] and author['commit_date']:
                        account_created = datetime.fromisoformat(author['created_at'].replace('Z', '+00:00'))
                        commit_date = datetime.fromisoformat(author['commit_date'].replace('Z', '+00:00'))
                        
                        # Account created within 30 days of first commit
                        if (commit_date - account_created).days < 30:
                            new_account_commits += 1
                except:
                    continue
            
            if new_account_commits > len(authors_info) * 0.5:  # More than 50% from new accounts
                bot_signals += 0.4
            
            total_signals += 0.4
        
        # Original timing analysis
        commit_times = []
        for edge in commits_data:
            commit = edge['node']
            try:
                commit_date = datetime.fromisoformat(commit['committedDate'].replace('Z', '+00:00'))
                commit_times.append(commit_date)
            except:
                continue
        
        if len(commit_times) > 5:
            intervals = []
            for i in range(1, len(commit_times)):
                interval = abs((commit_times[i-1] - commit_times[i]).total_seconds())
                intervals.append(interval)
            
            if intervals:
                interval_std = statistics.stdev(intervals) if len(intervals) > 1 else 0
                if interval_std < 60:  # Less than 1 minute variance
                    bot_signals += 0.3
                elif interval_std < 300:  # Less than 5 minutes
                    bot_signals += 0.1
                
                total_signals += 0.3
        
        if total_signals == 0:
            return 0.0
        
        return min(bot_signals / total_signals * 100, 100)

    def _compute_fake_engagement_risk_enhanced(self, repo_data: Dict[str, Any]) -> float:
        """Enhanced fake engagement detection with stargazer analysis"""
        stars = repo_data.get('stargazerCount', 0)
        forks = repo_data.get('forkCount', 0)
        watchers = repo_data.get('watchers', {}).get('totalCount', 0)
        
        if stars == 0:
            return 0.0
        
        risk_score = 0.0
        
        # Original metrics
        if forks > 0:
            star_fork_ratio = stars / forks
            if star_fork_ratio > 50:
                risk_score += 30
            elif star_fork_ratio > 20:
                risk_score += 15
        elif stars > 100:
            risk_score += 25
        
        # ENHANCEMENT: Analyze recent stargazers
        stargazers_data = repo_data.get('stargazers', {}).get('edges', [])
        if stargazers_data:
            suspicious_stargazers = 0
            
            for edge in stargazers_data:
                stargazer = edge['node']
                created_at = stargazer.get('createdAt')
                followers_count = stargazer.get('followers', {}).get('totalCount', 0)
                starred_at = edge.get('starredAt')
                
                # Check for bot-like accounts
                is_suspicious = False
                
                try:
                    if created_at and starred_at:
                        account_age = datetime.fromisoformat(starred_at.replace('Z', '+00:00')) - \
                                    datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                        
                        # New account (less than 30 days old when starred)
                        if account_age.days < 30:
                            is_suspicious = True
                        
                        # Very low followers for account age
                        if account_age.days > 365 and followers_count < 5:
                            is_suspicious = True
                except:
                    pass
                
                if is_suspicious:
                    suspicious_stargazers += 1
            
            # High percentage of suspicious stargazers
            if len(stargazers_data) > 0:
                suspicious_ratio = suspicious_stargazers / len(stargazers_data)
                if suspicious_ratio > 0.5:  # More than 50% suspicious
                    risk_score += 40
                elif suspicious_ratio > 0.3:  # More than 30% suspicious
                    risk_score += 25
        
        return min(risk_score, 100)

    # Include all other methods from original implementation with GraphQL data adaptation
    def _compute_structure_score(self, repo_data: Dict[str, Any]) -> float:
        """Evaluate repository structure from GraphQL object data"""
        score = 0.0
        
        repo_object = repo_data.get('object', {})
        if not repo_object or 'entries' not in repo_object:
            return 0.0
        
        entries = repo_object['entries']
        file_names = [entry['name'].lower() for entry in entries if entry['type'] == 'blob']
        dir_names = [entry['name'].lower() for entry in entries if entry['type'] == 'tree']
        
        # Essential files scoring
        essential_files = {
            'readme.md': 20, 'readme.txt': 15, 'readme': 10,
            'license': 15, 'license.md': 15, 'license.txt': 15,
            '.gitignore': 10, 'contributing.md': 8,
            'code_of_conduct.md': 5, 'security.md': 5,
            'changelog.md': 5, 'changelog': 3
        }
        
        for file_pattern, points in essential_files.items():
            if any(file_pattern in fname for fname in file_names):
                score += points
                break
        
        # CI/CD configuration
        ci_indicators = ['.github', '.gitlab-ci.yml', '.travis.yml', 'jenkinsfile', '.circleci']
        if any(indicator in dir_names or indicator in file_names for indicator in ci_indicators):
            score += 15
        
        # Documentation folder
        if any('doc' in dirname for dirname in dir_names):
            score += 10
        
        # Package management files
        package_files = ['package.json', 'requirements.txt', 'pom.xml', 'cargo.toml', 'go.mod']
        if any(pfile in file_names for pfile in package_files):
            score += 10
        
        return min(score, 100)

    def _compute_code_quality_score(self, repo_data: Dict[str, Any]) -> float:
        """Analyze code quality from GraphQL languages data"""
        score = 70.0
        
        languages_data = repo_data.get('languages', {}).get('edges', [])
        if not languages_data:
            return 50.0
        
        # Language diversity
        num_languages = len(languages_data)
        if num_languages == 1:
            score += 5
        elif 2 <= num_languages <= 4:
            score += 10
        elif num_languages > 4:
            score -= 5
        
        # Repository structure
        repo_object = repo_data.get('object', {})
        if repo_object and 'entries' in repo_object:
            dir_names = [entry['name'].lower() for entry in repo_object['entries'] if entry['type'] == 'tree']
            good_dirs = ['src', 'lib', 'app', 'components', 'utils', 'models', 'services']
            if any(good_dir in dir_names for good_dir in good_dirs):
                score += 10
        
        return min(max(score, 0), 100)

    def _compute_tests_score(self, repo_data: Dict[str, Any]) -> float:
        """Evaluate testing infrastructure from GraphQL data"""
        score = 0.0
        
        repo_object = repo_data.get('object', {})
        if not repo_object or 'entries' not in repo_object:
            return 0.0
        
        entries = repo_object['entries']
        file_names = [entry['name'].lower() for entry in entries if entry['type'] == 'blob']
        dir_names = [entry['name'].lower() for entry in entries if entry['type'] == 'tree']
        
        # Test directories
        test_dirs = ['test', 'tests', '__tests__', 'spec', 'specs']
        if any(test_dir in dir_names for test_dir in test_dirs):
            score += 40
        
        # Test files
        test_patterns = ['test_', '_test.', '.test.', '.spec.', '_spec.']
        if any(any(pattern in fname for pattern in test_patterns) for fname in file_names):
            score += 20
        
        # Testing frameworks
        test_frameworks = ['jest.config', 'pytest.ini', 'phpunit.xml', 'testng.xml']
        if any(framework in file_names for framework in test_frameworks):
            score += 20
        
        # CI presence
        if '.github' in dir_names:
            score += 20
        
        return min(score, 100)

    def _compute_security_score(self, repo_data: Dict[str, Any]) -> float:
        """Evaluate security practices from GraphQL data"""
        score = 60.0
        
        repo_object = repo_data.get('object', {})
        if not repo_object or 'entries' not in repo_object:
            return 30.0
        
        entries = repo_object['entries']
        file_names = [entry['name'].lower() for entry in entries if entry['type'] == 'blob']
        
        if '.gitignore' in file_names:
            score += 20
        
        security_files = ['security.md', 'security.txt', '.security']
        if any(sec_file in file_names for sec_file in security_files):
            score += 15
        
        dep_files = ['package-lock.json', 'yarn.lock', 'pipfile.lock', 'composer.lock']
        if any(dep_file in file_names for dep_file in dep_files):
            score += 10
        
        return min(max(score, 0), 100)

    def _compute_activity_continuity_score(self, repo_data: Dict[str, Any]) -> float:
        """Analyze commit activity from GraphQL commit history"""
        commits_data = repo_data.get('defaultBranchRef', {}).get('target', {}).get('history', {}).get('edges', [])
        
        if not commits_data:
            return 0.0
        
        commit_dates = []
        for edge in commits_data:
            commit = edge['node']
            try:
                commit_date = datetime.fromisoformat(commit['committedDate'].replace('Z', '+00:00'))
                commit_dates.append(commit_date)
            except:
                continue
        
        if not commit_dates:
            return 0.0
        
        commit_dates.sort(reverse=True)
        now = datetime.now(commit_dates[0].tzinfo)
        
        score = 0.0
        
        # Recent activity
        three_months_ago = now - timedelta(days=90)
        recent_commits = [d for d in commit_dates if d >= three_months_ago]
        
        if recent_commits:
            score += 30
            if len(recent_commits) >= 10:
                score += 20
        
        # Activity span
        if len(commit_dates) > 1:
            total_span = (commit_dates[0] - commit_dates[-1]).days
            if total_span > 365:
                score += 25
            elif total_span > 90:
                score += 15
        
        # Commit frequency
        if len(commits_data) >= 20:
            score += 15
        elif len(commits_data) >= 5:
            score += 10
        
        return min(score, 100)

    def _compute_commit_style_score(self, repo_data: Dict[str, Any]) -> float:
        """Analyze commit message quality from GraphQL data"""
        commits_data = repo_data.get('defaultBranchRef', {}).get('target', {}).get('history', {}).get('edges', [])
        
        if not commits_data:
            return 0.0
        
        messages = []
        for edge in commits_data:
            commit = edge['node']
            message = commit.get('message', '').strip()
            if message:
                messages.append(message)
        
        if not messages:
            return 0.0
        
        score = 50.0
        
        # Message length analysis
        lengths = [len(msg.split('\n')[0]) for msg in messages]
        avg_length = statistics.mean(lengths)
        
        if 20 <= avg_length <= 72:
            score += 20
        elif avg_length < 10:
            score -= 15
        
        # Uniqueness
        unique_ratio = len(set(messages)) / len(messages)
        if unique_ratio > 0.8:
            score += 15
        elif unique_ratio < 0.5:
            score -= 20
        
        # Conventional commits
        conventional_patterns = [
            r'^(feat|fix|docs|style|refactor|test|chore)(\(.+\))?: .+',
            r'^(add|update|remove|fix|improve): .+',
            r'^[A-Z][a-z]+ .+'
        ]
        
        conventional_count = sum(1 for message in messages 
                               if any(re.match(pattern, message.split('\n')[0], re.IGNORECASE) 
                                     for pattern in conventional_patterns))
        
        if conventional_count / len(messages) > 0.6:
            score += 15
        
        return min(max(score, 0), 100)

    def _compute_collaboration_score(self, repo_data: Dict[str, Any]) -> float:
        """Evaluate collaboration from GraphQL data"""
        score = 0.0
        
        # Contributors (from commit authors)
        commits_data = repo_data.get('defaultBranchRef', {}).get('target', {}).get('history', {}).get('edges', [])
        unique_authors = set()
        for edge in commits_data:
            commit = edge['node']
            author = commit.get('author', {})
            if author.get('name'):
                unique_authors.add(author['name'])
        
        num_contributors = len(unique_authors)
        
        if num_contributors > 0:
            if num_contributors == 1:
                score += 20
            elif 2 <= num_contributors <= 5:
                score += 40
            elif 6 <= num_contributors <= 20:
                score += 50
            else:
                score += 45
        
        # Issues and PRs
        issues_data = repo_data.get('issues', {}).get('edges', [])
        pulls_data = repo_data.get('pullRequests', {}).get('edges', [])
        
        if issues_data:
            score += min(len(issues_data) * 2, 20)
        
        if pulls_data:
            score += min(len(pulls_data) * 3, 25)
        
        # Stars and forks
        stars = repo_data.get('stargazerCount', 0)
        forks = repo_data.get('forkCount', 0)
        watchers = repo_data.get('watchers', {}).get('totalCount', 0)
        
        if stars > 0:
            score += min(stars // 10, 15)
        
        if forks > 0:
            score += min(forks // 5, 10)
        
        return min(score, 100)

    def _compute_maintenance_score(self, repo_data: Dict[str, Any]) -> float:
        """Evaluate maintenance from GraphQL data"""
        score = 50.0
        
        # Recent updates
        try:
            updated_at = datetime.fromisoformat(repo_data.get('updatedAt', '').replace('Z', '+00:00'))
            days_since_update = (datetime.now(updated_at.tzinfo) - updated_at).days
            
            if days_since_update <= 30:
                score += 25
            elif days_since_update <= 90:
                score += 15
            elif days_since_update <= 365:
                score += 5
            else:
                score -= 10
        except:
            pass
        
        # Releases
        releases_data = repo_data.get('releases', {}).get('edges', [])
        if releases_data:
            score += min(len(releases_data) * 5, 20)
            
            # Semantic versioning
            version_pattern = r'v?\d+\.\d+\.\d+'
            semantic_releases = [r for r in releases_data 
                               if re.match(version_pattern, r['node'].get('tagName', ''))]
            if semantic_releases:
                score += 10
        
        return min(max(score, 0), 100)

    def _compute_ai_code_probability(self, repo_data: Dict[str, Any]) -> float:
        """Estimate AI code probability from GraphQL data"""
        commits_data = repo_data.get('defaultBranchRef', {}).get('target', {}).get('history', {}).get('edges', [])
        
        if not commits_data:
            return 0.5
        
        ai_signals = 0.0
        total_signals = 0.0
        
        # Analyze commit messages
        messages = []
        for edge in commits_data:
            commit = edge['node']
            message = commit.get('message', '').strip()
            if message:
                messages.append(message)
        
        if messages:
            generic_patterns = [
                r'^(initial commit|first commit|add .+|update .+|fix .+)$',
                r'^(added|updated|fixed|removed) .+$',
                r'^.{1,10}$'
            ]
            
            generic_count = sum(1 for message in messages 
                              if any(re.match(pattern, message, re.IGNORECASE) 
                                    for pattern in generic_patterns))
            
            generic_ratio = generic_count / len(messages)
            ai_signals += generic_ratio * 0.3
            total_signals += 0.3
        
        if total_signals == 0:
            return 0.5
        
        return min(ai_signals / total_signals, 1.0)

    def _compute_doc_consistency_score(self, repo_data: Dict[str, Any]) -> float:
        """Check documentation consistency from GraphQL data"""
        score = 70.0
        
        readme_content = ""
        readme_data = repo_data.get('readme', {})
        if readme_data and 'text' in readme_data:
            readme_content = readme_data['text']
        
        if not readme_content:
            return 50.0
        
        # Language consistency check
        languages_data = repo_data.get('languages', {}).get('edges', [])
        if languages_data:
            readme_lower = readme_content.lower()
            
            tech_mentions = {
                'python': ['python', 'py', 'django', 'flask'],
                'javascript': ['javascript', 'js', 'node', 'react'],
                'java': ['java', 'spring', 'maven'],
                'go': ['go', 'golang'],
                'rust': ['rust', 'cargo'],
                'typescript': ['typescript', 'ts']
            }
            
            mentioned_techs = set()
            for tech, keywords in tech_mentions.items():
                if any(keyword in readme_lower for keyword in keywords):
                    mentioned_techs.add(tech)
            
            actual_languages = set(edge['node']['name'].lower() for edge in languages_data)
            
            if mentioned_techs and actual_languages:
                overlap = mentioned_techs.intersection(actual_languages)
                consistency_ratio = len(overlap) / max(len(mentioned_techs), len(actual_languages))
                
                if consistency_ratio > 0.8:
                    score += 20
                elif consistency_ratio > 0.5:
                    score += 10
                elif consistency_ratio < 0.3:
                    score -= 15
        
        return min(max(score, 0), 100)

    # Scoring calculation methods (same as original)
    def _calculate_quality_score(self, details: ScoreDetails) -> float:
        """Calculate composite quality score"""
        return (
            details.structure_score * self.QUALITY_WEIGHTS['structure'] +
            details.code_quality_score * self.QUALITY_WEIGHTS['code_quality'] +
            details.complexity_score * self.QUALITY_WEIGHTS['complexity'] +
            details.tests_score * self.QUALITY_WEIGHTS['tests'] +
            details.security_hygiene_score * self.QUALITY_WEIGHTS['security']
        )

    def _calculate_activity_score(self, details: ScoreDetails) -> float:
        """Calculate composite activity score"""
        return (
            details.activity_continuity_score * self.ACTIVITY_WEIGHTS['continuity'] +
            details.commit_style_score * self.ACTIVITY_WEIGHTS['commit_style'] +
            details.collaboration_score * self.ACTIVITY_WEIGHTS['collaboration'] +
            details.maintenance_score * self.ACTIVITY_WEIGHTS['maintenance']
        )

    def _calculate_authenticity_score(self, details: ScoreDetails) -> float:
        """Calculate composite authenticity score"""
        ai_code_score = (1 - details.ai_code_probability) * 100
        ai_text_score = (1 - details.ai_text_probability) * 100
        bot_activity_score = 100 - details.bot_like_activity_score
        fake_engagement_score = 100 - details.fake_engagement_risk
        
        return (
            ai_code_score * self.AUTHENTICITY_WEIGHTS['ai_code'] +
            ai_text_score * self.AUTHENTICITY_WEIGHTS['ai_text'] +
            details.doc_consistency_score * self.AUTHENTICITY_WEIGHTS['doc_consistency'] +
            bot_activity_score * self.AUTHENTICITY_WEIGHTS['bot_activity'] +
            fake_engagement_score * self.AUTHENTICITY_WEIGHTS['fake_engagement'] +
            details.human_variation_score * self.AUTHENTICITY_WEIGHTS['human_variation']
        )

    def _generate_explanation(self, overall: float, quality: float, activity: float, 
                            authenticity: float, details: ScoreDetails) -> str:
        """Generate human-readable explanation"""
        explanation_parts = []
        
        if overall >= 80:
            explanation_parts.append("Excellent repository with high quality across all metrics.")
        elif overall >= 60:
            explanation_parts.append("Good repository with solid fundamentals.")
        elif overall >= 40:
            explanation_parts.append("Repository shows promise but needs improvement.")
        else:
            explanation_parts.append("Repository needs significant improvement.")
        
        # Highlight new features
        if details.complexity_score >= 70:
            explanation_parts.append("Strong logic-to-boilerplate ratio indicates quality code structure.")
        
        if details.human_variation_score >= 70:
            explanation_parts.append("High human variation in commits suggests authentic authorship.")
        
        # Quality assessment
        quality_items = []
        if details.structure_score >= 80:
            quality_items.append("excellent structure")
        if details.tests_score >= 70:
            quality_items.append("good testing")
        if details.complexity_score >= 70:
            quality_items.append("clean code architecture")
        
        if quality_items:
            explanation_parts.append(f"Strengths: {', '.join(quality_items)}.")
        
        # Authenticity concerns
        if details.ai_code_probability > 0.7:
            explanation_parts.append("High AI code probability detected.")
        elif details.ai_text_probability > 0.7 and details.human_variation_score < 50:
            explanation_parts.append("Documentation may be AI-generated.")
        
        if details.fake_engagement_risk > 60:
            explanation_parts.append("Suspicious engagement patterns detected.")
        
        return " ".join(explanation_parts)


# CLI interface
async def analyze_repo_cli_optimized(repo_identifier: str, github_token: str = None) -> None:
    """CLI interface for optimized repository analysis"""
    async with OptimizedGitHubAnalyzer(github_token) as analyzer:
        try:
            result = await analyzer.analyze_repository(repo_identifier)
            
            print(json.dumps(asdict(result), indent=2))
            
            print(f"\n{'='*60}")
            print(f"OPTIMIZED GRAPHQL ANALYSIS SUMMARY")
            print(f"{'='*60}")
            print(f"Repository: {result.repo}")
            print(f"Overall Score: {result.overall_score}/100")
            print(f"Quality Score: {result.quality_score}/100")
            print(f"Activity Score: {result.activity_score}/100")
            print(f"Authenticity Score: {result.authenticity_score}/100")
            print(f"API Calls Saved: {result.api_calls_saved}")
            print(f"\nExplanation: {result.human_readable_explanation}")
            
            # Show new metrics
            print(f"\n🔍 Enhanced Metrics:")
            print(f"Complexity Score: {result.details.complexity_score:.1f}/100")
            print(f"Human Variation: {result.details.human_variation_score:.1f}/100")
            
        except Exception as e:
            print(f"Error analyzing repository: {str(e)}")


if __name__ == "__main__":
    import sys
    import os
    
    if len(sys.argv) < 2:
        print("Usage: python optimized_graphql_scorer.py <owner/repo> [github_token]")
        sys.exit(1)
    
    repo = sys.argv[1]
    token = sys.argv[2] if len(sys.argv) > 2 else os.getenv('GITHUB_TOKEN')
    
    asyncio.run(analyze_repo_cli_optimized(repo, token))