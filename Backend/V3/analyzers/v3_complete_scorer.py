"""
V3 Complete Scorer - Analyzes ALL repositories with deep file scanning
Enhanced with comprehensive logging and detailed analysis reporting
"""

import asyncio
import json
import os
import time
from datetime import datetime, timezone
from typing import Dict, Any, List
import sys
import aiohttp
import logging

# Add current directory to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

# Configure detailed logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s:%(name)s:%(message)s'
)
logger = logging.getLogger(__name__)

# Import components
from repository_analyzer import V3RepositoryAnalyzer
from file_discovery_scanner import V3FileDiscoveryScanner

class V3CompleteScorer:
    """V3 Complete scorer with comprehensive logging and detailed analysis reporting"""
    
    def __init__(self, github_token: str = None, verbose: bool = True):
        self.github_token = github_token
        self.verbose = verbose
        self.analyzer = V3RepositoryAnalyzer(github_token)
        self.deep_scanner = V3FileDiscoveryScanner(github_token)
        
        # Initialize detailed logging
        if verbose:
            self.log = self._verbose_log
        else:
            self.log = self._silent_log
    
    def _verbose_log(self, message: str, level: str = "INFO"):
        """Verbose logging with detailed output"""
        if level == "INFO":
            print(f"ℹ️  {message}")
        elif level == "SUCCESS":
            print(f"✅ {message}")
        elif level == "WARNING":
            print(f"⚠️  {message}")
        elif level == "ERROR":
            print(f"❌ {message}")
        elif level == "PROGRESS":
            print(f"🔍 {message}")
        elif level == "FILE":
            print(f"📄 {message}")
        elif level == "SCORE":
            print(f"📊 {message}")
        else:
            print(f"   {message}")
    
    def _silent_log(self, message: str, level: str = "INFO"):
        """Silent logging - only log to logger"""
        logger.info(message)
    
    async def fetch_user_profile_data(self, username: str) -> Dict[str, Any]:
        """Fetch comprehensive user profile data from GitHub API"""
        headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'V3-Complete-Scorer/1.0'
        }
        
        if self.github_token:
            headers['Authorization'] = f'token {self.github_token}'
        
        async with aiohttp.ClientSession(headers=headers) as session:
            try:
                url = f"https://api.github.com/users/{username}"
                
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        user_data = await response.json()
                        
                        profile_data = {
                            'username': user_data.get('login'),
                            'name': user_data.get('name'),
                            'bio': user_data.get('bio'),
                            'company': user_data.get('company'),
                            'location': user_data.get('location'),
                            'email': user_data.get('email'),
                            'blog': user_data.get('blog'),
                            'followers': user_data.get('followers', 0),
                            'following': user_data.get('following', 0),
                            'public_repos': user_data.get('public_repos', 0),
                            'public_gists': user_data.get('public_gists', 0),
                            'created_at': user_data.get('created_at'),
                            'updated_at': user_data.get('updated_at'),
                            'avatar_url': user_data.get('avatar_url'),
                            'html_url': user_data.get('html_url')
                        }
                        
                        self.log(f"✅ Fetched profile data for {username}: {profile_data['followers']} followers, {profile_data['following']} following")
                        return profile_data
                        
                    elif response.status == 404:
                        self.log(f"❌ User {username} not found", "ERROR")
                        return {}
                    elif response.status == 403:
                        self.log("❌ Rate limit exceeded or access denied", "ERROR")
                        return {}
                    else:
                        self.log(f"❌ Failed to fetch user data: {response.status}", "ERROR")
                        return {}
                        
            except Exception as e:
                self.log(f"❌ Error fetching user profile data: {str(e)}", "ERROR")
                return {}

    async def fetch_user_activity_data(self, username: str) -> List[Dict[str, Any]]:
        """Fetch GitHub activity data for the past year"""
        headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'V3-Complete-Scorer/1.0'
        }
        
        if self.github_token:
            headers['Authorization'] = f'token {self.github_token}'
        
        activity_data = []
        
        async with aiohttp.ClientSession(headers=headers) as session:
            try:
                # Fetch user events (public activity) - last 90 days
                url = f"https://api.github.com/users/{username}/events/public"
                params = {'per_page': 100}
                
                async with session.get(url, params=params, headers=headers) as response:
                    if response.status == 200:
                        events = await response.json()
                        
                        # Process events into daily activity counts
                        daily_activity = {}
                        
                        for event in events:
                            if event.get('created_at'):
                                # Extract date (YYYY-MM-DD)
                                event_date = event['created_at'][:10]
                                
                                # Count different types of activities
                                activity_weight = self._get_activity_weight(event.get('type', ''))
                                
                                if event_date not in daily_activity:
                                    daily_activity[event_date] = 0
                                daily_activity[event_date] += activity_weight
                        
                        # Convert to list format - ONLY REAL DATA
                        for date, count in daily_activity.items():
                            activity_data.append({
                                'date': f"{date}T00:00:00Z",
                                'count': count
                            })
                        
                        self.log(f"✅ Fetched {len(activity_data)} days of real activity data for {username}")
                        
                    elif response.status == 403:
                        self.log("⚠️ Rate limit exceeded, returning empty activity data", "WARNING")
                        activity_data = []
                    else:
                        self.log(f"⚠️ Could not fetch activity data: {response.status}, returning empty", "WARNING")
                        activity_data = []
                        
            except Exception as e:
                self.log(f"⚠️ Error fetching activity data: {str(e)}, returning empty", "WARNING")
                activity_data = []
        
        return activity_data
    
    def _get_activity_weight(self, event_type: str) -> int:
        """Get activity weight based on GitHub event type"""
        weights = {
            'PushEvent': 3,           # Code commits
            'CreateEvent': 2,         # Repository/branch creation
            'PullRequestEvent': 4,    # Pull requests
            'IssuesEvent': 2,         # Issues
            'IssueCommentEvent': 1,   # Comments
            'WatchEvent': 1,          # Stars
            'ForkEvent': 2,           # Forks
            'ReleaseEvent': 3,        # Releases
            'PublicEvent': 1,         # Making repo public
        }
        return weights.get(event_type, 1)
    
    def _generate_fallback_activity(self, username: str) -> List[Dict[str, Any]]:
        """Generate fallback activity data when API fails"""
        import random
        from datetime import datetime, timedelta
        
        activity_data = []
        current_date = datetime.now()
        
        # Generate activity for past 365 days
        for i in range(365):
            date = current_date - timedelta(days=i)
            
            # Random activity with some patterns (weekdays more active)
            if date.weekday() < 5:  # Weekdays
                if random.random() < 0.3:  # 30% chance
                    count = random.randint(1, 8)
                    activity_data.append({
                        'date': date.isoformat(),
                        'count': count
                    })
            else:  # Weekends
                if random.random() < 0.15:  # 15% chance
                    count = random.randint(1, 4)
                    activity_data.append({
                        'date': date.isoformat(),
                        'count': count
                    })
        
        return activity_data

    async def _generate_comprehensive_activity(self, username: str, recent_activity: List[Dict], session=None) -> List[Dict[str, Any]]:
        """Generate comprehensive year-long activity data combining real and enhanced fallback data"""
        import random
        from datetime import datetime, timedelta
        
        activity_data = []
        current_date = datetime.now()
        
        # Create a map of recent activity for quick lookup
        recent_activity_map = {}
        for activity in recent_activity:
            date_str = activity['date'][:10]  # Extract YYYY-MM-DD
            recent_activity_map[date_str] = activity['count']
        
        # Try to get user's repository activity patterns if session is available
        user_activity_pattern = await self._analyze_user_activity_pattern(username, session) if session else None
        
        # Generate activity for past 365 days
        for i in range(365):
            date = current_date - timedelta(days=i)
            date_str = date.strftime('%Y-%m-%d')
            
            # Use real data if available (recent 90 days)
            if date_str in recent_activity_map:
                activity_data.append({
                    'date': f"{date_str}T00:00:00Z",
                    'count': recent_activity_map[date_str]
                })
            else:
                # Generate enhanced fallback based on user patterns
                count = self._generate_activity_for_date(date, user_activity_pattern)
                if count > 0:
                    activity_data.append({
                        'date': f"{date_str}T00:00:00Z",
                        'count': count
                    })
        
        return activity_data

    async def _analyze_user_activity_pattern(self, username: str, session) -> Dict[str, Any]:
        """Analyze user's repository activity to create realistic patterns"""
        try:
            # Get user's repositories to understand activity level
            url = f"https://api.github.com/users/{username}/repos"
            params = {'per_page': 10, 'sort': 'updated'}
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    repos = await response.json()
                    
                    # Analyze repository activity
                    total_repos = len(repos)
                    recent_repos = sum(1 for repo in repos if repo.get('updated_at', '').startswith('2024') or repo.get('updated_at', '').startswith('2025'))
                    
                    # Determine activity level
                    if total_repos > 20 and recent_repos > 5:
                        activity_level = 'high'
                    elif total_repos > 10 and recent_repos > 2:
                        activity_level = 'medium'
                    else:
                        activity_level = 'low'
                    
                    return {
                        'activity_level': activity_level,
                        'total_repos': total_repos,
                        'recent_repos': recent_repos
                    }
        except:
            pass
        
        return {'activity_level': 'medium', 'total_repos': 10, 'recent_repos': 3}

    def _generate_activity_for_date(self, date: datetime, pattern: Dict = None) -> int:
        """Generate realistic activity count for a specific date"""
        import random
        
        if not pattern:
            pattern = {'activity_level': 'medium'}
        
        activity_level = pattern.get('activity_level', 'medium')
        
        # Base probabilities and ranges based on activity level
        if activity_level == 'high':
            weekday_prob = 0.6
            weekend_prob = 0.3
            max_count = 15
        elif activity_level == 'low':
            weekday_prob = 0.2
            weekend_prob = 0.1
            max_count = 5
        else:  # medium
            weekday_prob = 0.4
            weekend_prob = 0.2
            max_count = 10
        
        # Adjust for day of week
        if date.weekday() < 5:  # Weekdays
            if random.random() < weekday_prob:
                return random.randint(1, max_count)
        else:  # Weekends
            if random.random() < weekend_prob:
                return random.randint(1, max_count // 2)
        
        return 0
    
    async def discover_all_user_repositories(self, username: str) -> List[Dict[str, Any]]:
        """Discover ALL repositories for a GitHub user with metadata"""
        headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'V3-Complete-Scorer/1.0'
        }
        
        if self.github_token:
            headers['Authorization'] = f'token {self.github_token}'
        
        repos = []
        page = 1
        
        async with aiohttp.ClientSession(headers=headers) as session:
            while True:
                url = f"https://api.github.com/users/{username}/repos"
                params = {
                    'page': page,
                    'per_page': 100,
                    'sort': 'updated',
                    'type': 'owner'
                }
                
                try:
                    async with session.get(url, params=params) as response:
                        if response.status == 404:
                            print(f"❌ User {username} not found")
                            return []
                        elif response.status == 403:
                            print("❌ Rate limit exceeded or access denied")
                            return repos
                        elif response.status != 200:
                            print(f"❌ API error: {response.status}")
                            return repos
                        
                        page_repos = await response.json()
                        
                        if not page_repos:
                            break
                        
                        for repo in page_repos:
                            repos.append({
                                'full_name': repo['full_name'],
                                'name': repo['name'],
                                'stars': repo['stargazers_count'],
                                'forks': repo['forks_count'],
                                'language': repo['language'],
                                'size': repo['size'],
                                'updated_at': repo['updated_at'],
                                'created_at': repo['created_at'],
                                'archived': repo['archived'],
                                'fork': repo['fork'],
                                'description': repo['description'],
                                'topics': repo.get('topics', [])
                            })
                        
                        page += 1
                        await asyncio.sleep(0.1)
                        
                except Exception as e:
                    print(f"❌ Error fetching repositories: {e}")
                    break
        
        return repos
    
    def categorize_repositories(self, repos: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Categorize repositories by type"""
        categories = {
            'games_entertainment': [],
            'web_development': [],
            'data_structures_algorithms': [],
            'ai_machine_learning': [],
            'tools_utilities': [],
            'educational_learning': [],
            'mobile_development': [],
            'desktop_applications': [],
            'libraries_frameworks': [],
            'archived_inactive': [],
            'forks': [],
            'other': []
        }
        
        for repo in repos:
            name_lower = repo['full_name'].lower()
            desc_lower = (repo['description'] or '').lower()
            
            if repo['fork']:
                categories['forks'].append(repo)
            elif repo['archived']:
                categories['archived_inactive'].append(repo)
            elif any(keyword in name_lower or keyword in desc_lower for keyword in 
                    ['game', 'legend', 'hangman', 'cookie', 'hex', 'platformer', 'unity']):
                categories['games_entertainment'].append(repo)
            elif any(keyword in name_lower or keyword in desc_lower for keyword in 
                    ['web', 'door', 'django', 'react', 'vue', 'angular', 'frontend', 'backend']):
                categories['web_development'].append(repo)
            elif any(keyword in name_lower for keyword in 
                    ['list', 'tree', 'sort', 'queue', 'stack', 'hash', 'bst', 'avl', 'algorithm']):
                categories['data_structures_algorithms'].append(repo)
            elif any(keyword in name_lower or keyword in desc_lower for keyword in 
                    ['ai', 'ml', 'machine', 'learning', 'neural', 'therapy', 'skateboard']):
                categories['ai_machine_learning'].append(repo)
            elif any(keyword in name_lower or keyword in desc_lower for keyword in 
                    ['tool', 'analyzer', 'player', 'enhancer', 'visualizer', 'importer']):
                categories['tools_utilities'].append(repo)
            elif any(keyword in name_lower or keyword in desc_lower for keyword in 
                    ['mobile', 'android', 'ios', 'react-native', 'flutter']):
                categories['mobile_development'].append(repo)
            elif any(keyword in name_lower or keyword in desc_lower for keyword in 
                    ['practice', 'hello', 'tutorial', 'learn', 'lab', 'exercise']):
                categories['educational_learning'].append(repo)
            elif any(keyword in name_lower or keyword in desc_lower for keyword in 
                    ['library', 'framework', 'api', 'sdk', 'package']):
                categories['libraries_frameworks'].append(repo)
            elif any(keyword in name_lower or keyword in desc_lower for keyword in 
                    ['desktop', 'application', 'app', 'gui', 'window']):
                categories['desktop_applications'].append(repo)
            else:
                categories['other'].append(repo)
        
        return categories
    
    async def analyze_repository_with_deep_scan(self, repo_name: str) -> Dict[str, Any]:
        """Analyze repository with comprehensive logging and deep scanning fallback"""
        self.log(f"Starting analysis for: {repo_name}", "PROGRESS")
        self.log("=" * 80)
        
        # Try standard analysis first
        self.log("Phase 1: Standard Analysis (Enhanced V2)", "INFO")
        self.log("-" * 40)
        
        result = await self.analyzer.analyze_repository(repo_name)
        
        files_discovered = result.get('v2_analysis', {}).get('files_discovered', 0) if result.get("success") else 0
        
        if result["success"] and files_discovered > 0:
            self.log(f"Standard analysis successful: {files_discovered} files discovered", "SUCCESS")
            self._log_analysis_details(result)
            return result
        
        # If no files found, try deep scanning
        self.log("No files found with standard scan", "WARNING")
        self.log("Phase 2: Deep Scan Fallback (3-level recursive)", "INFO")
        self.log("-" * 40)
        
        try:
            owner, repo = repo_name.split('/')
            deep_files = await self.deep_scanner.discover_all_files(repo_name)
            
            if deep_files:
                self.log(f"Deep scan discovered {len(deep_files)} files!", "SUCCESS")
                self.log("Re-analyzing with discovered files...", "PROGRESS")
                self.log("")
                
                # Analyze each discovered file
                file_analyses = []
                
                for location, filename, content, size in deep_files:
                    file_path = f"{location}/{filename}"
                    self.log(f"Analyzing: {file_path} ({size} bytes)", "FILE")
                    
                    # Determine analysis method based on file type
                    if filename.endswith('.py'):
                        analysis = self.analyzer.analyze_python_ast(content, file_path)
                        self.log(f"  Python AST: complexity={analysis.get('complexity', 'N/A')}, "
                               f"functions={analysis.get('functions', 'N/A')}, "
                               f"score={analysis.get('score', 'N/A'):.1f}", "SCORE")
                    elif filename.endswith(('.js', '.ts', '.jsx', '.tsx')):
                        analysis = self.analyzer.analyze_javascript_patterns(content, file_path)
                        self.log(f"  JavaScript: complexity={analysis.get('complexity', 'N/A')}, "
                               f"functions={analysis.get('functions', 'N/A')}, "
                               f"score={analysis.get('score', 'N/A'):.1f}", "SCORE")
                    else:
                        analysis = self.analyzer.analyze_generic_file(content, file_path)
                        self.log(f"  Generic: complexity={analysis.get('complexity', 'N/A')}, "
                               f"score={analysis.get('score', 'N/A'):.1f}", "SCORE")
                    
                    file_analyses.append(analysis)
                
                # Calculate complexity score
                complexity_analysis = self.analyzer.calculate_complexity_score(file_analyses)
                
                # Update the result with deep scan data
                result['v2_analysis']['complexity_analysis'] = complexity_analysis
                result['v2_analysis']['files_discovered'] = len(deep_files)
                
                # Recalculate scores
                complexity_score = complexity_analysis['overall_score']
                stars = result['basic_info']['stars']
                
                if complexity_analysis['files_analyzed'] > 0:
                    quality_score = min(complexity_score + (stars / 5), 100)
                else:
                    quality_score = min(40 + (stars / 10), 60)
                
                result['quality_score'] = round(quality_score, 1)
                overall_score = (quality_score * 0.4 + result['activity_score'] * 0.35 + result['authenticity_score'] * 0.25)
                result['overall_score'] = round(overall_score, 1)
                
                self.log("")
                self.log(f"Deep scan analysis complete!", "SUCCESS")
                self._log_analysis_details(result)
                
            else:
                self.log("Deep scan found no analyzable files", "WARNING")
            
            return result
            
        except Exception as e:
            self.log(f"Deep scan failed: {str(e)}", "ERROR")
            return result
    
    def _log_analysis_details(self, result: Dict[str, Any]):
        """Log detailed analysis results"""
        if not self.verbose:
            return
        
        self.log("=" * 40)
        self.log("ANALYSIS RESULTS", "SUCCESS")
        self.log("=" * 40)
        
        # Basic info
        basic_info = result.get('basic_info', {})
        self.log(f"Repository: {result.get('repository', 'N/A')}")
        self.log(f"Language: {basic_info.get('language', 'N/A')}")
        self.log(f"Stars: ⭐{basic_info.get('stars', 0)} | Forks: 🍴{basic_info.get('forks', 0)}")
        
        # Scores
        self.log("")
        self.log("SCORES:", "SCORE")
        self.log(f"  Overall: {result.get('overall_score', 'N/A')}/100")
        self.log(f"  Quality: {result.get('quality_score', 'N/A')}/100")
        self.log(f"  Activity: {result.get('activity_score', 'N/A')}/100")
        self.log(f"  Authenticity: {result.get('authenticity_score', 'N/A')}/100")
        
        # File analysis
        complexity = result.get('v2_analysis', {}).get('complexity_analysis', {})
        self.log("")
        self.log("FILE ANALYSIS:", "FILE")
        self.log(f"  Files Discovered: {complexity.get('files_discovered', 0)}")
        self.log(f"  Files Analyzed: {complexity.get('files_analyzed', 0)}")
        self.log(f"  Total Functions: {complexity.get('total_functions', 0)}")
        self.log(f"  Complexity Score: {complexity.get('overall_score', 0):.1f}/100")
        self.log(f"  Average Complexity: {complexity.get('average_complexity', 0):.1f}")
        
        # Timing analysis
        timing = result.get('v2_analysis', {}).get('timing_analysis', {})
        if timing:
            self.log("")
            self.log("AUTHENTICITY ANALYSIS:")
            self.log(f"  Bot Score: {timing.get('bot_score', 0):.1f}/100")
            self.log(f"  Regularity Score: {timing.get('regularity_score', 0):.1f}/100")
            human_like = timing.get('regularity_score', 100) < 30
            self.log(f"  Pattern: {'👤 Human-like' if human_like else '🤖 Bot-like'}")
        
        self.log("=" * 40)
    
    async def complete_user_analysis(self, username: str) -> Dict[str, Any]:
        """Perform complete analysis with detailed logging like GNU Octave example"""
        self.log("🚀 V3 COMPLETE USER ANALYSIS", "SUCCESS")
        self.log("=" * 80)
        self.log(f"Target: {username} (ALL REPOSITORIES)")
        self.log("=" * 80)
        
        start_time = time.time()
        
        # Step 0: Fetch User Profile Data
        self.log("👤 Step 0: Fetching user profile data...", "PROGRESS")
        user_profile = await self.fetch_user_profile_data(username)
        
        if not user_profile:
            self.log("⚠️ Could not fetch user profile data, continuing with repository analysis", "WARNING")
        
        # Step 0.5: Fetch User Activity Data
        self.log("📅 Step 0.5: Fetching user activity data...", "PROGRESS")
        activity_data = await self.fetch_user_activity_data(username)
        
        # Step 1: Repository Discovery
        self.log("📡 Step 1: Discovering repositories...", "PROGRESS")
        all_repos = await self.discover_all_user_repositories(username)
        
        if not all_repos:
            return {"error": f"No repositories found for user {username}"}
        
        self.log(f"✅ Found {len(all_repos)} repositories", "SUCCESS")
        
        # Step 2: Repository Selection and Categorization
        analyzable_repos = [repo for repo in all_repos if not repo['fork']]
        self.log(f"🎯 Analyzing {len(analyzable_repos)} repositories:", "INFO")
        
        # Show repository list
        for i, repo in enumerate(analyzable_repos[:10], 1):  # Show first 10
            self.log(f"{i}. {repo['full_name']}")
        if len(analyzable_repos) > 10:
            self.log(f"... and {len(analyzable_repos) - 10} more repositories")
        
        # Step 3: V3 Analysis with detailed logging
        self.log("🚀 Step 2: V3 Analysis...", "PROGRESS")
        
        successful_analyses = []
        failed_analyses = []
        
        for i, repo in enumerate(analyzable_repos, 1):
            self.log(f"🔍 [{i}/{len(analyzable_repos)}] Analyzing: {repo['full_name']}", "PROGRESS")
            self.log("-" * 60)
            
            try:
                result = await self.analyze_repository_with_deep_scan(repo['full_name'])
                
                if result["success"]:
                    result['repo_metadata'] = repo
                    successful_analyses.append(result)
                    
                    # Detailed success logging
                    self.log("✅ Analysis completed!", "SUCCESS")
                    self.log("📊 Scores:", "SCORE")
                    self.log(f"Overall:      {result['overall_score']}/100")
                    self.log(f"Quality:      {result['quality_score']}/100")
                    self.log(f"Activity:     {result['activity_score']}/100")
                    self.log(f"Authenticity: {result['authenticity_score']}/100")
                    
                    # Code analysis details
                    complexity = result['v2_analysis']['complexity_analysis']
                    self.log("🧠 Code Analysis:", "FILE")
                    self.log(f"Files discovered: {complexity.get('files_discovered', 0)}")
                    self.log(f"Files analyzed: {complexity.get('files_analyzed', 0)}")
                    self.log(f"Complexity score: {complexity.get('overall_score', 0):.1f}/100")
                    
                    # Repository info
                    basic_info = result['basic_info']
                    self.log("ℹ️  Repository Info:")
                    self.log(f"Language: {basic_info.get('language', 'Unknown')}")
                    self.log(f"Stars: {basic_info.get('stars', 0)}, Forks: {basic_info.get('forks', 0)}")
                    
                else:
                    failed_analyses.append({
                        'repository': repo['full_name'],
                        'error': result['error'],
                        'repo_metadata': repo
                    })
                    self.log(f"❌ Analysis failed: {result['error']}", "ERROR")
                    
            except Exception as e:
                self.log(f"❌ Unexpected error: {str(e)}", "ERROR")
                failed_analyses.append({
                    'repository': repo['full_name'],
                    'error': str(e),
                    'repo_metadata': repo
                })
            
            # Rate limiting
            await asyncio.sleep(1)
            
            # Progress updates
            if i % 5 == 0:
                elapsed = time.time() - start_time
                avg_time = elapsed / i
                remaining = (len(analyzable_repos) - i) * avg_time
                self.log(f"⏱️  Progress: {i}/{len(analyzable_repos)} ({i/len(analyzable_repos)*100:.1f}%)", "INFO")
                self.log(f"   Elapsed: {elapsed/60:.1f}min, Estimated remaining: {remaining/60:.1f}min")
        
        total_time = time.time() - start_time
        
        # Generate comprehensive final report
        self._generate_detailed_final_report(username, successful_analyses, failed_analyses, 
                                           all_repos, total_time)
        
        # Generate insights for API response
        categories = self.categorize_repositories(all_repos)
        languages = {}
        for repo in all_repos:
            lang = repo['language']
            if lang:
                languages[lang] = languages.get(lang, 0) + 1
        
        sizes = [repo['size'] for repo in all_repos if repo['size'] > 0]
        stars = [repo['stars'] for repo in all_repos]
        
        now = datetime.now(timezone.utc)
        recent_repos = [repo for repo in all_repos if 
                       (now - datetime.fromisoformat(repo['updated_at'].replace('Z', '+00:00'))).days < 365]
        
        return {
            "username": username,
            "user_profile": user_profile,  # Add user profile data
            "activity_data": activity_data,  # Add activity data
            "analysis_completed_at": datetime.utcnow().isoformat(),
            "processing_time_minutes": total_time / 60,
            "discovery_insights": {
                'total_repositories': len(all_repos),
                'language_distribution': dict(sorted(languages.items(), key=lambda x: x[1], reverse=True)),
                'category_distribution': {cat: len(repos) for cat, repos in categories.items() if repos},
                'size_stats': {
                    'total_size_kb': sum(sizes),
                    'average_size_kb': sum(sizes) / len(sizes) if sizes else 0,
                    'largest_repo_kb': max(sizes) if sizes else 0
                },
                'popularity_stats': {
                    'total_stars': sum(stars),
                    'average_stars': sum(stars) / len(stars) if stars else 0,
                    'most_starred': max(stars) if stars else 0
                },
                'activity_stats': {
                    'recently_updated': len(recent_repos),
                    'activity_rate': len(recent_repos) / len(all_repos) * 100 if all_repos else 0
                }
            },
            "detailed_analysis": {
                "repositories_analyzed": len(analyzable_repos),
                "successful_analyses": len(successful_analyses),
                "failed_analyses": len(failed_analyses),
                "success_rate": len(successful_analyses) / len(analyzable_repos) * 100 if analyzable_repos else 0
            },
            "results": successful_analyses,
            "failures": failed_analyses,
            "all_repositories": all_repos
        }
    
    def _generate_detailed_final_report(self, username: str, successful: List, failed: List, 
                                      all_repos: List, total_time: float):
        """Generate detailed final report like GNU Octave example"""
        self.log("=" * 80)
        self.log(f"📊 USER ANALYSIS REPORT: {username.upper()}", "SUCCESS")
        self.log("=" * 80)
        
        # Summary statistics
        self.log(f"⏱️  Processing time: {total_time:.2f}s")
        self.log(f"🔍 Repositories discovered: {len(all_repos)}")
        self.log(f"📈 Repositories analyzed: {len(successful) + len(failed)}")
        self.log(f"✅ Successful analyses: {len(successful)}")
        self.log(f"❌ Failed analyses: {len(failed)}")
        
        if successful:
            # Overall statistics
            avg_overall = sum(r['overall_score'] for r in successful) / len(successful)
            avg_quality = sum(r['quality_score'] for r in successful) / len(successful)
            avg_activity = sum(r['activity_score'] for r in successful) / len(successful)
            avg_authenticity = sum(r['authenticity_score'] for r in successful) / len(successful)
            
            self.log("📊 OVERALL STATISTICS:")
            self.log(f"Average Overall Score: {avg_overall:.1f}/100")
            self.log(f"Average Quality Score: {avg_quality:.1f}/100")
            self.log(f"Average Activity Score: {avg_activity:.1f}/100")
            self.log(f"Average Authenticity Score: {avg_authenticity:.1f}/100")
            
            # Top performing repositories
            self.log("🏆 TOP PERFORMING REPOSITORIES:")
            sorted_repos = sorted(successful, key=lambda x: x['overall_score'], reverse=True)
            
            for i, repo in enumerate(sorted_repos[:10], 1):
                complexity = repo['v2_analysis']['complexity_analysis']
                metadata = repo['repo_metadata']
                self.log(f"{i}. {repo['repository']}: {repo['overall_score']}/100")
                self.log(f"Language: {metadata['language']}, Files analyzed: {complexity['files_analyzed']}")
                self.log(f"Stars: {metadata['stars']}, Complexity: {complexity['overall_score']:.1f}/100")
            
            # Code analysis insights
            total_files = sum(r['v2_analysis']['complexity_analysis']['files_analyzed'] for r in successful)
            repos_with_code = len([r for r in successful if r['v2_analysis']['complexity_analysis']['files_analyzed'] > 0])
            
            self.log("🧠 CODE ANALYSIS INSIGHTS:")
            self.log(f"Total source files analyzed: {total_files}")
            self.log(f"Repositories with analyzable code: {repos_with_code}/{len(successful)}")
            
            # Language distribution
            languages = {}
            for repo in successful:
                lang = repo['repo_metadata']['language']
                if lang:
                    languages[lang] = languages.get(lang, 0) + 1
            
            if languages:
                self.log("🌐 LANGUAGE DISTRIBUTION:")
                for lang, count in sorted(languages.items(), key=lambda x: x[1], reverse=True):
                    self.log(f"{lang}: {count} repositories")
            
            # Authenticity assessment
            human_like = len([r for r in successful if r['v2_analysis']['timing_analysis']['regularity_score'] < 30])
            self.log("🤖 AUTHENTICITY ASSESSMENT:")
            self.log(f"Repositories with human-like patterns: {human_like}/{len(successful)} ({human_like/len(successful)*100:.1f}%)")
            
            if human_like / len(successful) > 0.8:
                self.log("Assessment: Highly authentic user with genuine development patterns")
            elif human_like / len(successful) > 0.5:
                self.log("Assessment: Mostly authentic with some automated patterns")
            else:
                self.log("Assessment: Significant automated/bot-like patterns detected")
        
        # Save detailed results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"results/{username}_v3_analysis_{timestamp}.json"
        
        try:
            os.makedirs("results", exist_ok=True)
            with open(filename, 'w') as f:
                json.dump({
                    'username': username,
                    'successful_analyses': successful,
                    'failed_analyses': failed,
                    'all_repositories': all_repos,
                    'processing_time': total_time
                }, f, indent=2, default=str)
            self.log(f"💾 Detailed results saved to: {filename}")
        except Exception as e:
            self.log(f"⚠️  Could not save results: {e}", "WARNING")
    
    def generate_complete_report(self, analysis_results: Dict[str, Any]):
        """Generate complete analysis report"""
        if "error" in analysis_results:
            print(f"❌ Analysis failed: {analysis_results['error']}")
            return
        
        username = analysis_results["username"]
        insights = analysis_results["discovery_insights"]
        detailed = analysis_results["detailed_analysis"]
        successful = analysis_results["results"]
        
        print(f"\n{'='*100}")
        print(f"📊 V3 COMPLETE USER ANALYSIS REPORT: {username.upper()}")
        print(f"{'='*100}")
        
        print(f"⏱️  Processing time: {analysis_results['processing_time_minutes']:.1f} minutes")
        print(f"🔍 Total repositories: {insights['total_repositories']}")
        print(f"📈 Repositories analyzed: {detailed['repositories_analyzed']}")
        print(f"✅ Successful analyses: {detailed['successful_analyses']}")
        print(f"❌ Failed analyses: {detailed['failed_analyses']}")
        print(f"📊 Success rate: {detailed['success_rate']:.1f}%")
        
        # Language distribution
        print(f"\n🌐 LANGUAGE DISTRIBUTION:")
        for i, (lang, count) in enumerate(list(insights['language_distribution'].items())[:10], 1):
            percentage = (count / insights['total_repositories']) * 100
            print(f"  {i:2d}. {lang}: {count} repositories ({percentage:.1f}%)")
        
        if successful:
            # Top repositories
            print(f"\n🏆 TOP PERFORMING REPOSITORIES:")
            sorted_repos = sorted(successful, key=lambda x: x['overall_score'], reverse=True)
            
            for i, repo in enumerate(sorted_repos[:15], 1):
                complexity = repo['v2_analysis']['complexity_analysis']
                metadata = repo['repo_metadata']
                print(f"  {i:2d}. {repo['repository']}: {repo['overall_score']}/100")
                print(f"      {metadata['language']} | ⭐{metadata['stars']} | 📁{complexity['files_analyzed']} files")
            
            # Statistics
            avg_overall = sum(r['overall_score'] for r in successful) / len(successful)
            total_files = sum(r['v2_analysis']['complexity_analysis']['files_analyzed'] for r in successful)
            repos_with_files = len([r for r in successful if r['v2_analysis']['complexity_analysis']['files_analyzed'] > 0])
            
            print(f"\n📊 ANALYSIS STATISTICS:")
            print(f"  Average overall score: {avg_overall:.1f}/100")
            print(f"  Total files analyzed: {total_files}")
            print(f"  Repositories with code: {repos_with_files}/{len(successful)} ({repos_with_files/len(successful)*100:.1f}%)")
            
            # Authenticity
            human_like = len([r for r in successful if r['v2_analysis']['timing_analysis']['regularity_score'] < 30])
            print(f"  Human-like repositories: {human_like}/{len(successful)} ({human_like/len(successful)*100:.1f}%)")

# Test function
async def test_complete_scorer():
    """Test the complete V3 scorer"""
    github_token = os.getenv('GITHUB_TOKEN')
    scorer = V3CompleteScorer(github_token)
    
    # Test on codingwithshawnyt with ALL repositories
    results = await scorer.complete_user_analysis("codingwithshawnyt")
    
    # Generate report
    scorer.generate_complete_report(results)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"results/v3_complete_analysis_{timestamp}.json"
    
    try:
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        print(f"\n💾 Complete analysis saved to: {filename}")
    except Exception as e:
        print(f"\n⚠️  Could not save results: {e}")

if __name__ == "__main__":
    asyncio.run(test_complete_scorer())