"""
Advanced GitHub Repository Scoring System
Comprehensive evaluation of repository quality, activity, and authenticity
"""

import asyncio
import json
import re
import statistics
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
    tests_score: float = 0.0
    security_hygiene_score: float = 0.0
    
    # Activity metrics
    activity_continuity_score: float = 0.0
    commit_style_score: float = 0.0
    collaboration_score: float = 0.0
    maintenance_score: float = 0.0
    
    # AI/Authenticity metrics
    ai_code_probability: float = 0.0
    ai_text_probability: float = 0.0
    doc_consistency_score: float = 0.0
    bot_like_activity_score: float = 0.0
    fake_engagement_risk: float = 0.0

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

class GitHubAnalyzer:
    """Advanced GitHub repository analyzer with comprehensive scoring"""
    
    def __init__(self, github_token: Optional[str] = None):
        self.github_token = github_token
        self.session = None
        
        # Scoring weights (configurable)
        self.QUALITY_WEIGHTS = {
            'structure': 0.25,
            'code_quality': 0.30,
            'tests': 0.25,
            'security': 0.20
        }
        
        self.ACTIVITY_WEIGHTS = {
            'continuity': 0.30,
            'commit_style': 0.25,
            'collaboration': 0.25,
            'maintenance': 0.20
        }
        
        self.AUTHENTICITY_WEIGHTS = {
            'ai_code': 0.25,
            'ai_text': 0.25,
            'doc_consistency': 0.20,
            'bot_activity': 0.15,
            'fake_engagement': 0.15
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
                'Authorization': f'token {self.github_token}' if self.github_token else None,
                'Accept': 'application/vnd.github.v3+json',
                'User-Agent': 'GitHub-Repo-Analyzer/1.0'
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
            
            logger.info(f"Starting analysis of {repo_id}")
            
            # Fetch all repository data
            repo_data = await self._fetch_repository_data(owner, repo_name)
            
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
                timestamp=datetime.utcnow().isoformat()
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

    async def _fetch_repository_data(self, owner: str, repo: str) -> Dict[str, Any]:
        """Fetch comprehensive repository data from GitHub API"""
        data = {}
        
        # Basic repository info
        data['repo'] = await self._github_api_call(f'/repos/{owner}/{repo}')
        
        # Repository contents (file tree)
        data['contents'] = await self._github_api_call(f'/repos/{owner}/{repo}/contents')
        
        # Languages
        data['languages'] = await self._github_api_call(f'/repos/{owner}/{repo}/languages')
        
        # Commits (last 100)
        data['commits'] = await self._github_api_call(f'/repos/{owner}/{repo}/commits?per_page=100')
        
        # Contributors
        data['contributors'] = await self._github_api_call(f'/repos/{owner}/{repo}/contributors')
        
        # Issues and PRs
        data['issues'] = await self._github_api_call(f'/repos/{owner}/{repo}/issues?state=all&per_page=100')
        data['pulls'] = await self._github_api_call(f'/repos/{owner}/{repo}/pulls?state=all&per_page=100')
        
        # Releases
        data['releases'] = await self._github_api_call(f'/repos/{owner}/{repo}/releases')
        
        # README content
        try:
            readme = await self._github_api_call(f'/repos/{owner}/{repo}/readme')
            if readme and 'content' in readme:
                import base64
                data['readme_content'] = base64.b64decode(readme['content']).decode('utf-8')
        except:
            data['readme_content'] = ""
        
        return data

    async def _github_api_call(self, endpoint: str) -> Optional[Dict]:
        """Make authenticated GitHub API call"""
        url = f"https://api.github.com{endpoint}"
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                elif response.status == 404:
                    return None
                else:
                    logger.warning(f"GitHub API call failed: {response.status} for {endpoint}")
                    return None
        except Exception as e:
            logger.error(f"Error calling GitHub API {endpoint}: {str(e)}")
            return None

    async def _compute_all_metrics(self, repo_data: Dict[str, Any]) -> ScoreDetails:
        """Compute all scoring metrics"""
        details = ScoreDetails()
        
        # Quality metrics
        details.structure_score = self._compute_structure_score(repo_data)
        details.code_quality_score = self._compute_code_quality_score(repo_data)
        details.tests_score = self._compute_tests_score(repo_data)
        details.security_hygiene_score = self._compute_security_score(repo_data)
        
        # Activity metrics
        details.activity_continuity_score = self._compute_activity_continuity_score(repo_data)
        details.commit_style_score = self._compute_commit_style_score(repo_data)
        details.collaboration_score = self._compute_collaboration_score(repo_data)
        details.maintenance_score = self._compute_maintenance_score(repo_data)
        
        # AI/Authenticity metrics
        details.ai_code_probability = self._compute_ai_code_probability(repo_data)
        details.ai_text_probability = self._compute_ai_text_probability(repo_data)
        details.doc_consistency_score = self._compute_doc_consistency_score(repo_data)
        details.bot_like_activity_score = self._compute_bot_activity_score(repo_data)
        details.fake_engagement_risk = self._compute_fake_engagement_risk(repo_data)
        
        return details

    def _compute_structure_score(self, repo_data: Dict[str, Any]) -> float:
        """Evaluate repository structure and essential files"""
        score = 0.0
        max_score = 100.0
        
        contents = repo_data.get('contents', [])
        if not contents:
            return 0.0
        
        file_names = [item['name'].lower() for item in contents if item['type'] == 'file']
        dir_names = [item['name'].lower() for item in contents if item['type'] == 'dir']
        
        # Essential files scoring
        essential_files = {
            'readme.md': 20,
            'readme.txt': 15,
            'readme': 10,
            'license': 15,
            'license.md': 15,
            'license.txt': 15,
            '.gitignore': 10,
            'contributing.md': 8,
            'code_of_conduct.md': 5,
            'security.md': 5,
            'changelog.md': 5,
            'changelog': 3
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
        
        return min(score, max_score)

    def _compute_code_quality_score(self, repo_data: Dict[str, Any]) -> float:
        """Analyze code quality indicators"""
        score = 70.0  # Base score
        
        languages = repo_data.get('languages', {})
        if not languages:
            return 50.0
        
        # Language diversity bonus (but not too much)
        num_languages = len(languages)
        if num_languages == 1:
            score += 5  # Focused project
        elif 2 <= num_languages <= 4:
            score += 10  # Good diversity
        elif num_languages > 4:
            score -= 5  # Potentially unfocused
        
        # Repository size analysis
        repo_info = repo_data.get('repo', {})
        size_kb = repo_info.get('size', 0)
        
        if 100 <= size_kb <= 50000:  # Reasonable size
            score += 10
        elif size_kb > 100000:  # Very large
            score -= 5
        
        # Code organization (based on file structure)
        contents = repo_data.get('contents', [])
        dir_names = [item['name'].lower() for item in contents if item['type'] == 'dir']
        
        # Common good structure patterns
        good_dirs = ['src', 'lib', 'app', 'components', 'utils', 'models', 'services']
        if any(good_dir in dir_names for good_dir in good_dirs):
            score += 10
        
        return min(max(score, 0), 100)

    def _compute_tests_score(self, repo_data: Dict[str, Any]) -> float:
        """Evaluate testing infrastructure"""
        score = 0.0
        
        contents = repo_data.get('contents', [])
        if not contents:
            return 0.0
        
        file_names = [item['name'].lower() for item in contents]
        dir_names = [item['name'].lower() for item in contents if item['type'] == 'dir']
        
        # Test directories
        test_dirs = ['test', 'tests', '__tests__', 'spec', 'specs']
        has_test_dir = any(test_dir in dir_names for test_dir in test_dirs)
        if has_test_dir:
            score += 40
        
        # Test files in root
        test_file_patterns = ['test_', '_test.', '.test.', '.spec.', '_spec.']
        has_test_files = any(
            any(pattern in fname for pattern in test_file_patterns)
            for fname in file_names
        )
        if has_test_files:
            score += 20
        
        # Testing framework indicators
        test_frameworks = [
            'jest.config', 'pytest.ini', 'phpunit.xml', 'testng.xml',
            'karma.conf', 'mocha.opts', '.rspec'
        ]
        if any(framework in file_names for framework in test_frameworks):
            score += 20
        
        # CI that likely runs tests
        ci_dirs = [item for item in contents if item['name'] == '.github']
        if ci_dirs:
            score += 20  # Assume CI runs tests
        
        return min(score, 100)

    def _compute_security_score(self, repo_data: Dict[str, Any]) -> float:
        """Evaluate security practices"""
        score = 60.0  # Base score
        
        contents = repo_data.get('contents', [])
        if not contents:
            return 30.0
        
        file_names = [item['name'].lower() for item in contents]
        
        # .gitignore presence
        if '.gitignore' in file_names:
            score += 20
        
        # Security policy
        security_files = ['security.md', 'security.txt', '.security']
        if any(sec_file in file_names for sec_file in security_files):
            score += 15
        
        # Dependency management
        dep_files = ['package-lock.json', 'yarn.lock', 'pipfile.lock', 'composer.lock']
        if any(dep_file in file_names for dep_file in dep_files):
            score += 10
        
        # No obvious secrets in file names (basic check)
        suspicious_files = ['config.json', 'secrets.json', '.env', 'credentials']
        if any(sus_file in file_names for sus_file in suspicious_files):
            score -= 15
        
        return min(max(score, 0), 100)

    def _compute_activity_continuity_score(self, repo_data: Dict[str, Any]) -> float:
        """Analyze commit activity patterns"""
        commits = repo_data.get('commits', [])
        if not commits:
            return 0.0
        
        # Parse commit dates
        commit_dates = []
        for commit in commits:
            try:
                date_str = commit['commit']['author']['date']
                commit_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                commit_dates.append(commit_date)
            except:
                continue
        
        if not commit_dates:
            return 0.0
        
        commit_dates.sort(reverse=True)  # Most recent first
        now = datetime.now(commit_dates[0].tzinfo)
        
        # Recent activity (last 3 months)
        three_months_ago = now - timedelta(days=90)
        recent_commits = [d for d in commit_dates if d >= three_months_ago]
        
        score = 0.0
        
        # Recent activity bonus
        if recent_commits:
            score += 30
            
            # Consistency bonus
            if len(recent_commits) >= 10:
                score += 20
        
        # Overall activity span
        if len(commit_dates) > 1:
            total_span = (commit_dates[0] - commit_dates[-1]).days
            if total_span > 365:  # Active for over a year
                score += 25
            elif total_span > 90:  # Active for over 3 months
                score += 15
        
        # Commit frequency analysis
        if len(commits) >= 20:
            score += 15
        elif len(commits) >= 5:
            score += 10
        
        # Avoid "dump and run" pattern
        if len(commits) > 1:
            first_day_commits = [d for d in commit_dates if d.date() == commit_dates[-1].date()]
            if len(first_day_commits) < len(commits) * 0.8:  # Less than 80% on first day
                score += 10
        
        return min(score, 100)

    def _compute_commit_style_score(self, repo_data: Dict[str, Any]) -> float:
        """Analyze commit message quality and patterns"""
        commits = repo_data.get('commits', [])
        if not commits:
            return 0.0
        
        messages = []
        for commit in commits:
            try:
                message = commit['commit']['message'].strip()
                messages.append(message)
            except:
                continue
        
        if not messages:
            return 0.0
        
        score = 50.0  # Base score
        
        # Message length analysis
        lengths = [len(msg.split('\n')[0]) for msg in messages]  # First line only
        avg_length = statistics.mean(lengths)
        
        if 20 <= avg_length <= 72:  # Good commit message length
            score += 20
        elif avg_length < 10:  # Too short
            score -= 15
        
        # Avoid identical messages
        unique_messages = len(set(messages))
        if unique_messages / len(messages) > 0.8:  # 80% unique
            score += 15
        elif unique_messages / len(messages) < 0.5:  # Less than 50% unique
            score -= 20
        
        # Look for conventional commit patterns
        conventional_patterns = [
            r'^(feat|fix|docs|style|refactor|test|chore)(\(.+\))?: .+',
            r'^(add|update|remove|fix|improve): .+',
            r'^[A-Z][a-z]+ .+'  # Capitalized first word
        ]
        
        conventional_count = 0
        for message in messages:
            first_line = message.split('\n')[0]
            if any(re.match(pattern, first_line, re.IGNORECASE) for pattern in conventional_patterns):
                conventional_count += 1
        
        if conventional_count / len(messages) > 0.6:  # 60% follow patterns
            score += 15
        
        return min(max(score, 0), 100)

    def _compute_collaboration_score(self, repo_data: Dict[str, Any]) -> float:
        """Evaluate collaboration indicators"""
        score = 0.0
        
        contributors = repo_data.get('contributors', [])
        issues = repo_data.get('issues', [])
        pulls = repo_data.get('pulls', [])
        repo_info = repo_data.get('repo', {})
        
        # Number of contributors
        if contributors:
            num_contributors = len(contributors)
            if num_contributors == 1:
                score += 20  # Solo project
            elif 2 <= num_contributors <= 5:
                score += 40  # Small team
            elif 6 <= num_contributors <= 20:
                score += 50  # Medium team
            else:
                score += 45  # Large team
        
        # Issues and PRs activity
        if issues:
            score += min(len(issues) * 2, 20)  # Up to 20 points for issues
        
        if pulls:
            score += min(len(pulls) * 3, 25)  # Up to 25 points for PRs
        
        # Stars and forks (community engagement)
        stars = repo_info.get('stargazers_count', 0)
        forks = repo_info.get('forks_count', 0)
        
        if stars > 0:
            score += min(stars // 10, 15)  # Up to 15 points for stars
        
        if forks > 0:
            score += min(forks // 5, 10)  # Up to 10 points for forks
        
        return min(score, 100)

    def _compute_maintenance_score(self, repo_data: Dict[str, Any]) -> float:
        """Evaluate maintenance and project health"""
        score = 50.0  # Base score
        
        repo_info = repo_data.get('repo', {})
        releases = repo_data.get('releases', [])
        issues = repo_data.get('issues', [])
        
        # Recent updates
        try:
            updated_at = datetime.fromisoformat(repo_info.get('updated_at', '').replace('Z', '+00:00'))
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
        
        # Releases/tags
        if releases:
            score += min(len(releases) * 5, 20)
            
            # Semantic versioning check
            version_pattern = r'v?\d+\.\d+\.\d+'
            semantic_releases = [r for r in releases if re.match(version_pattern, r.get('tag_name', ''))]
            if semantic_releases:
                score += 10
        
        # Issue management
        if issues:
            open_issues = [i for i in issues if i.get('state') == 'open']
            closed_issues = [i for i in issues if i.get('state') == 'closed']
            
            if closed_issues and open_issues:
                close_rate = len(closed_issues) / len(issues)
                if close_rate > 0.8:
                    score += 15
                elif close_rate > 0.6:
                    score += 10
        
        return min(max(score, 0), 100)

    def _compute_ai_code_probability(self, repo_data: Dict[str, Any]) -> float:
        """Estimate likelihood of AI-generated code"""
        # This is a simplified heuristic-based approach
        # In production, you'd integrate with specialized AI detection models
        
        commits = repo_data.get('commits', [])
        if not commits:
            return 0.5  # Neutral
        
        ai_signals = 0.0
        total_signals = 0.0
        
        # Analyze commit patterns
        commit_messages = []
        for commit in commits:
            try:
                message = commit['commit']['message'].strip()
                commit_messages.append(message)
            except:
                continue
        
        if commit_messages:
            # Very generic commit messages
            generic_patterns = [
                r'^(initial commit|first commit|add .+|update .+|fix .+)$',
                r'^(added|updated|fixed|removed) .+$',
                r'^.{1,10}$'  # Very short messages
            ]
            
            generic_count = 0
            for message in commit_messages:
                if any(re.match(pattern, message, re.IGNORECASE) for pattern in generic_patterns):
                    generic_count += 1
            
            generic_ratio = generic_count / len(commit_messages)
            ai_signals += generic_ratio * 0.3
            total_signals += 0.3
        
        # Repository structure analysis
        contents = repo_data.get('contents', [])
        if contents:
            # Very clean, template-like structure
            has_perfect_structure = all(
                item['name'] in ['README.md', 'src', 'tests', 'docs', '.gitignore', 'LICENSE']
                for item in contents
            )
            if has_perfect_structure and len(contents) <= 6:
                ai_signals += 0.2
            total_signals += 0.2
        
        # README analysis (basic)
        readme_content = repo_data.get('readme_content', '')
        if readme_content:
            # Generic phrases common in AI-generated READMEs
            ai_phrases = [
                'this project is a powerful',
                'comprehensive solution',
                'cutting-edge technology',
                'state-of-the-art',
                'robust and scalable',
                'user-friendly interface'
            ]
            
            ai_phrase_count = sum(1 for phrase in ai_phrases if phrase.lower() in readme_content.lower())
            ai_signals += min(ai_phrase_count * 0.1, 0.3)
            total_signals += 0.3
        
        # Commit timing analysis
        if len(commits) > 5:
            commit_dates = []
            for commit in commits:
                try:
                    date_str = commit['commit']['author']['date']
                    commit_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    commit_dates.append(commit_date)
                except:
                    continue
            
            if commit_dates:
                # Check for suspiciously regular intervals
                if len(commit_dates) > 3:
                    intervals = []
                    for i in range(1, len(commit_dates)):
                        interval = abs((commit_dates[i] - commit_dates[i-1]).total_seconds())
                        intervals.append(interval)
                    
                    # Very regular intervals might indicate automation
                    if intervals:
                        interval_std = statistics.stdev(intervals) if len(intervals) > 1 else 0
                        if interval_std < 3600:  # Less than 1 hour standard deviation
                            ai_signals += 0.2
                
                total_signals += 0.2
        
        if total_signals == 0:
            return 0.5
        
        return min(ai_signals / total_signals, 1.0)

    def _compute_ai_text_probability(self, repo_data: Dict[str, Any]) -> float:
        """Estimate likelihood of AI-generated text content"""
        readme_content = repo_data.get('readme_content', '')
        if not readme_content:
            return 0.5
        
        ai_signals = 0.0
        total_signals = 0.0
        
        # Length analysis
        word_count = len(readme_content.split())
        if word_count > 100:
            # Very long READMEs might be AI-generated
            if word_count > 500:
                ai_signals += 0.2
            total_signals += 0.2
        
        # Generic phrases and buzzwords
        ai_indicators = [
            'cutting-edge', 'state-of-the-art', 'robust and scalable',
            'comprehensive solution', 'powerful tool', 'user-friendly',
            'seamless integration', 'innovative approach', 'advanced features',
            'high-performance', 'enterprise-grade', 'world-class'
        ]
        
        ai_phrase_count = sum(1 for phrase in ai_indicators if phrase.lower() in readme_content.lower())
        ai_signals += min(ai_phrase_count * 0.05, 0.3)
        total_signals += 0.3
        
        # Repetitive structure
        lines = readme_content.split('\n')
        if len(lines) > 10:
            # Check for repetitive patterns
            header_pattern = r'^#+\s+'
            headers = [line for line in lines if re.match(header_pattern, line)]
            
            if len(headers) > 5:
                # Very structured with many headers
                ai_signals += 0.1
            total_signals += 0.1
        
        # Overly formal language patterns
        formal_patterns = [
            r'this project (aims to|seeks to|is designed to)',
            r'our (solution|approach|methodology)',
            r'(furthermore|moreover|additionally|consequently)',
            r'(utilize|leverage|implement|facilitate)'
        ]
        
        formal_count = sum(1 for pattern in formal_patterns 
                          if re.search(pattern, readme_content, re.IGNORECASE))
        ai_signals += min(formal_count * 0.05, 0.2)
        total_signals += 0.2
        
        if total_signals == 0:
            return 0.5
        
        return min(ai_signals / total_signals, 1.0)

    def _compute_doc_consistency_score(self, repo_data: Dict[str, Any]) -> float:
        """Check consistency between documentation and actual code"""
        score = 70.0  # Base score
        
        readme_content = repo_data.get('readme_content', '')
        contents = repo_data.get('contents', [])
        languages = repo_data.get('languages', {})
        
        if not readme_content or not contents:
            return 50.0
        
        # Check if mentioned technologies match repository languages
        readme_lower = readme_content.lower()
        
        # Common technology mentions
        tech_mentions = {
            'python': ['python', 'py', 'django', 'flask', 'fastapi'],
            'javascript': ['javascript', 'js', 'node', 'react', 'vue', 'angular'],
            'java': ['java', 'spring', 'maven', 'gradle'],
            'go': ['go', 'golang'],
            'rust': ['rust', 'cargo'],
            'typescript': ['typescript', 'ts'],
            'c++': ['c++', 'cpp'],
            'c#': ['c#', 'csharp', '.net'],
            'php': ['php', 'laravel', 'symfony'],
            'ruby': ['ruby', 'rails']
        }
        
        mentioned_techs = set()
        for tech, keywords in tech_mentions.items():
            if any(keyword in readme_lower for keyword in keywords):
                mentioned_techs.add(tech)
        
        actual_languages = set(lang.lower() for lang in languages.keys())
        
        # Check consistency
        if mentioned_techs and actual_languages:
            overlap = mentioned_techs.intersection(actual_languages)
            consistency_ratio = len(overlap) / max(len(mentioned_techs), len(actual_languages))
            
            if consistency_ratio > 0.8:
                score += 20
            elif consistency_ratio > 0.5:
                score += 10
            elif consistency_ratio < 0.3:
                score -= 15
        
        # Check for file/folder mentions in README
        file_names = [item['name'] for item in contents]
        dir_names = [item['name'] for item in contents if item['type'] == 'dir']
        
        mentioned_files = 0
        for name in file_names + dir_names:
            if name.lower() in readme_lower:
                mentioned_files += 1
        
        if mentioned_files > 0:
            score += min(mentioned_files * 2, 10)
        
        return min(max(score, 0), 100)

    def _compute_bot_activity_score(self, repo_data: Dict[str, Any]) -> float:
        """Detect bot-like activity patterns"""
        commits = repo_data.get('commits', [])
        if not commits:
            return 0.0
        
        bot_signals = 0.0
        total_signals = 0.0
        
        # Analyze commit timing patterns
        commit_times = []
        for commit in commits:
            try:
                date_str = commit['commit']['author']['date']
                commit_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                commit_times.append(commit_date)
            except:
                continue
        
        if len(commit_times) > 5:
            # Check for suspiciously regular intervals
            intervals = []
            for i in range(1, len(commit_times)):
                interval = (commit_times[i-1] - commit_times[i]).total_seconds()
                intervals.append(abs(interval))
            
            if intervals:
                # Very regular intervals (within 1 minute variance)
                interval_std = statistics.stdev(intervals) if len(intervals) > 1 else 0
                if interval_std < 60:  # Less than 1 minute standard deviation
                    bot_signals += 0.4
                elif interval_std < 300:  # Less than 5 minutes
                    bot_signals += 0.2
                
                total_signals += 0.4
        
        # Check commit messages for bot patterns
        commit_messages = []
        for commit in commits:
            try:
                message = commit['commit']['message'].strip()
                commit_messages.append(message)
            except:
                continue
        
        if commit_messages:
            # Identical commit messages
            unique_ratio = len(set(commit_messages)) / len(commit_messages)
            if unique_ratio < 0.3:  # Less than 30% unique
                bot_signals += 0.3
            elif unique_ratio < 0.5:  # Less than 50% unique
                bot_signals += 0.1
            
            total_signals += 0.3
            
            # Bot-like message patterns
            bot_patterns = [
                r'^automated commit',
                r'^auto-update',
                r'^bot:',
                r'^\[bot\]',
                r'^update \d+$',
                r'^commit \d+$'
            ]
            
            bot_message_count = 0
            for message in commit_messages:
                if any(re.match(pattern, message, re.IGNORECASE) for pattern in bot_patterns):
                    bot_message_count += 1
            
            if bot_message_count > 0:
                bot_signals += min(bot_message_count / len(commit_messages), 0.3)
            
            total_signals += 0.3
        
        if total_signals == 0:
            return 0.0
        
        return min(bot_signals / total_signals * 100, 100)

    def _compute_fake_engagement_risk(self, repo_data: Dict[str, Any]) -> float:
        """Assess risk of fake stars/engagement"""
        repo_info = repo_data.get('repo', {})
        
        stars = repo_info.get('stargazers_count', 0)
        forks = repo_info.get('forks_count', 0)
        watchers = repo_info.get('watchers_count', 0)
        
        if stars == 0:
            return 0.0
        
        risk_score = 0.0
        
        # Unusual star-to-fork ratio
        if forks > 0:
            star_fork_ratio = stars / forks
            if star_fork_ratio > 50:  # Very high star-to-fork ratio
                risk_score += 30
            elif star_fork_ratio > 20:
                risk_score += 15
        elif stars > 100:  # Many stars but no forks
            risk_score += 25
        
        # Star-to-watcher ratio
        if watchers > 0:
            star_watcher_ratio = stars / watchers
            if star_watcher_ratio > 10:  # Unusual ratio
                risk_score += 20
        
        # Repository age vs stars
        try:
            created_at = datetime.fromisoformat(repo_info.get('created_at', '').replace('Z', '+00:00'))
            age_days = (datetime.now(created_at.tzinfo) - created_at).days
            
            if age_days > 0:
                stars_per_day = stars / age_days
                if stars_per_day > 10:  # Very rapid star accumulation
                    risk_score += 25
                elif stars_per_day > 5:
                    risk_score += 15
        except:
            pass
        
        # Very round numbers (potential indicator of fake engagement)
        if stars % 100 == 0 and stars > 100:
            risk_score += 10
        
        return min(risk_score, 100)

    def _calculate_quality_score(self, details: ScoreDetails) -> float:
        """Calculate composite quality score"""
        return (
            details.structure_score * self.QUALITY_WEIGHTS['structure'] +
            details.code_quality_score * self.QUALITY_WEIGHTS['code_quality'] +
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
        # Convert probabilities to scores (lower probability = higher authenticity)
        ai_code_score = (1 - details.ai_code_probability) * 100
        ai_text_score = (1 - details.ai_text_probability) * 100
        bot_activity_score = 100 - details.bot_like_activity_score
        fake_engagement_score = 100 - details.fake_engagement_risk
        
        return (
            ai_code_score * self.AUTHENTICITY_WEIGHTS['ai_code'] +
            ai_text_score * self.AUTHENTICITY_WEIGHTS['ai_text'] +
            details.doc_consistency_score * self.AUTHENTICITY_WEIGHTS['doc_consistency'] +
            bot_activity_score * self.AUTHENTICITY_WEIGHTS['bot_activity'] +
            fake_engagement_score * self.AUTHENTICITY_WEIGHTS['fake_engagement']
        )

    def _generate_explanation(self, overall: float, quality: float, activity: float, 
                            authenticity: float, details: ScoreDetails) -> str:
        """Generate human-readable explanation"""
        explanation_parts = []
        
        # Overall assessment
        if overall >= 80:
            explanation_parts.append("This is an excellent repository with high quality across all metrics.")
        elif overall >= 60:
            explanation_parts.append("This is a good repository with solid fundamentals.")
        elif overall >= 40:
            explanation_parts.append("This repository shows promise but has areas for improvement.")
        else:
            explanation_parts.append("This repository needs significant improvement in multiple areas.")
        
        # Quality strengths and weaknesses
        quality_items = []
        if details.structure_score >= 80:
            quality_items.append("excellent project structure")
        if details.tests_score >= 70:
            quality_items.append("good testing coverage")
        if details.security_hygiene_score >= 80:
            quality_items.append("strong security practices")
        
        if quality_items:
            explanation_parts.append(f"Strengths include {', '.join(quality_items)}.")
        
        # Areas for improvement
        improvement_items = []
        if details.structure_score < 50:
            improvement_items.append("missing essential files (README, LICENSE)")
        if details.tests_score < 40:
            improvement_items.append("insufficient testing infrastructure")
        if details.collaboration_score < 30:
            improvement_items.append("limited community engagement")
        
        if improvement_items:
            explanation_parts.append(f"Areas for improvement: {', '.join(improvement_items)}.")
        
        # Authenticity concerns
        if details.ai_code_probability > 0.7:
            explanation_parts.append("High likelihood of AI-generated code detected.")
        elif details.ai_text_probability > 0.7:
            explanation_parts.append("Documentation may be AI-generated.")
        
        if details.bot_like_activity_score > 60:
            explanation_parts.append("Commit patterns suggest possible automated activity.")
        
        if details.fake_engagement_risk > 50:
            explanation_parts.append("Engagement metrics show potential irregularities.")
        
        return " ".join(explanation_parts)


# CLI and API interfaces
async def analyze_repo_cli(repo_identifier: str, github_token: str = None) -> None:
    """CLI interface for repository analysis"""
    async with GitHubAnalyzer(github_token) as analyzer:
        try:
            result = await analyzer.analyze_repository(repo_identifier)
            
            # Print JSON result
            print(json.dumps(asdict(result), indent=2))
            
            # Print human-readable summary
            print(f"\n{'='*60}")
            print(f"REPOSITORY ANALYSIS SUMMARY")
            print(f"{'='*60}")
            print(f"Repository: {result.repo}")
            print(f"Overall Score: {result.overall_score}/100")
            print(f"Quality Score: {result.quality_score}/100")
            print(f"Activity Score: {result.activity_score}/100")
            print(f"Authenticity Score: {result.authenticity_score}/100")
            print(f"\nExplanation: {result.human_readable_explanation}")
            
        except Exception as e:
            print(f"Error analyzing repository: {str(e)}")


# FastAPI endpoint (for integration)
def create_analysis_endpoint():
    """Create FastAPI endpoint for repository analysis"""
    from fastapi import FastAPI, HTTPException
    from pydantic import BaseModel
    
    app = FastAPI(title="GitHub Repository Analyzer", version="1.0.0")
    
    class AnalysisRequest(BaseModel):
        repo: str
        github_token: Optional[str] = None
    
    @app.post("/analyze")
    async def analyze_repository(request: AnalysisRequest):
        """Analyze a GitHub repository"""
        try:
            async with GitHubAnalyzer(request.github_token) as analyzer:
                result = await analyzer.analyze_repository(request.repo)
                return asdict(result)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    return app


# Example usage
if __name__ == "__main__":
    import sys
    import os
    
    if len(sys.argv) < 2:
        print("Usage: python test_score.py <owner/repo> [github_token]")
        sys.exit(1)
    
    repo = sys.argv[1]
    token = sys.argv[2] if len(sys.argv) > 2 else os.getenv('GITHUB_TOKEN')
    
    asyncio.run(analyze_repo_cli(repo, token))