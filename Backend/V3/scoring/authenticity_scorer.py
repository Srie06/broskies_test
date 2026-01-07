"""
V3 Authenticity Scoring Module
Advanced bot detection and authenticity analysis for V3 system
"""

import statistics
from datetime import datetime, timezone
from typing import Dict, Any, List
import re

class V3AuthenticityScorer:
    """Advanced authenticity and bot detection scoring for V3 system"""
    
    def __init__(self):
        self.bot_indicators = {
            'regular_intervals': 30,  # Points for regular commit intervals
            'identical_messages': 25,  # Points for identical commit messages
            'time_patterns': 20,      # Points for unnatural time patterns
            'bulk_commits': 15,       # Points for bulk commit patterns
            'automated_patterns': 10   # Points for automated commit patterns
        }
    
    def analyze_commit_authenticity(self, commits: List[Dict], contributors: List[Dict]) -> Dict[str, Any]:
        """Analyze commit patterns for bot detection and authenticity scoring"""
        if not commits:
            return self._default_authenticity_analysis()
        
        try:
            # Analyze commit timing patterns
            timing_analysis = self._analyze_commit_timing(commits)
            
            # Analyze commit message patterns
            message_analysis = self._analyze_commit_messages(commits)
            
            # Analyze contributor patterns
            contributor_analysis = self._analyze_contributors(contributors)
            
            # Calculate overall bot score
            bot_score = self._calculate_bot_score(timing_analysis, message_analysis, contributor_analysis)
            
            # Calculate authenticity score (inverse of bot score)
            authenticity_score = max(100 - bot_score, 0)
            
            return {
                'timing_analysis': timing_analysis,
                'message_analysis': message_analysis,
                'contributor_analysis': contributor_analysis,
                'bot_score': bot_score,
                'authenticity_score': authenticity_score,
                'regularity_score': timing_analysis.get('regularity_score', 0),
                'human_like': authenticity_score > 70
            }
            
        except Exception as e:
            return self._default_authenticity_analysis(str(e))
    
    def _analyze_commit_timing(self, commits: List[Dict]) -> Dict[str, Any]:
        """Analyze commit timing patterns for regularity detection"""
        try:
            commit_times = []
            
            for commit in commits:
                commit_date = commit.get('commit', {}).get('author', {}).get('date')
                if commit_date:
                    try:
                        dt = datetime.fromisoformat(commit_date.replace('Z', '+00:00'))
                        commit_times.append(dt)
                    except:
                        continue
            
            if len(commit_times) < 2:
                return {'regularity_score': 0, 'pattern': 'insufficient_data'}
            
            # Sort commit times
            commit_times.sort()
            
            # Calculate intervals between commits
            intervals = []
            for i in range(1, len(commit_times)):
                interval = (commit_times[i] - commit_times[i-1]).total_seconds()
                intervals.append(interval)
            
            if not intervals:
                return {'regularity_score': 0, 'pattern': 'no_intervals'}
            
            # Calculate regularity metrics
            mean_interval = statistics.mean(intervals)
            std_deviation = statistics.stdev(intervals) if len(intervals) > 1 else 0
            
            # Calculate regularity score (higher = more regular/bot-like)
            if mean_interval == 0:
                regularity_score = 100
            else:
                coefficient_of_variation = std_deviation / mean_interval
                regularity_score = max(0, 100 - (coefficient_of_variation * 50))
            
            # Analyze time-of-day patterns
            hours = [dt.hour for dt in commit_times]
            hour_variance = statistics.variance(hours) if len(hours) > 1 else 12
            
            # Analyze day-of-week patterns
            weekdays = [dt.weekday() for dt in commit_times]
            weekday_variance = statistics.variance(weekdays) if len(weekdays) > 1 else 3
            
            return {
                'regularity_score': min(regularity_score, 100),
                'mean_interval_hours': mean_interval / 3600,
                'std_deviation_hours': std_deviation / 3600,
                'coefficient_of_variation': coefficient_of_variation if mean_interval > 0 else 0,
                'hour_variance': hour_variance,
                'weekday_variance': weekday_variance,
                'total_commits': len(commits),
                'pattern': 'regular' if regularity_score > 70 else 'irregular'
            }
            
        except Exception as e:
            return {'regularity_score': 0, 'pattern': 'analysis_error', 'error': str(e)}
    
    def _analyze_commit_messages(self, commits: List[Dict]) -> Dict[str, Any]:
        """Analyze commit message patterns for automated patterns"""
        try:
            messages = []
            
            for commit in commits:
                message = commit.get('commit', {}).get('message', '').strip()
                if message:
                    messages.append(message)
            
            if not messages:
                return {'similarity_score': 0, 'pattern': 'no_messages'}
            
            # Check for identical messages
            unique_messages = set(messages)
            uniqueness_ratio = len(unique_messages) / len(messages)
            
            # Check for automated patterns
            automated_patterns = [
                r'^(update|fix|add|remove|delete)\s*$',
                r'^(initial commit|first commit)$',
                r'^\d+$',  # Just numbers
                r'^(wip|work in progress)$',
                r'^(test|testing)$',
                r'^(merge|merged).*',
                r'^(auto|automatic|automated).*'
            ]
            
            automated_count = 0
            for message in messages:
                message_lower = message.lower()
                for pattern in automated_patterns:
                    if re.match(pattern, message_lower):
                        automated_count += 1
                        break
            
            automated_ratio = automated_count / len(messages)
            
            # Calculate similarity score (higher = more bot-like)
            similarity_score = (1 - uniqueness_ratio) * 50 + automated_ratio * 50
            
            return {
                'similarity_score': min(similarity_score, 100),
                'uniqueness_ratio': uniqueness_ratio,
                'automated_ratio': automated_ratio,
                'total_messages': len(messages),
                'unique_messages': len(unique_messages),
                'pattern': 'automated' if similarity_score > 60 else 'human'
            }
            
        except Exception as e:
            return {'similarity_score': 0, 'pattern': 'analysis_error', 'error': str(e)}
    
    def _analyze_contributors(self, contributors: List[Dict]) -> Dict[str, Any]:
        """Analyze contributor patterns"""
        try:
            if not contributors:
                return {'contributor_score': 0, 'pattern': 'no_contributors'}
            
            # Single contributor might indicate personal project (more authentic)
            if len(contributors) == 1:
                return {
                    'contributor_score': 10,  # Low bot score for single contributor
                    'contributor_count': 1,
                    'pattern': 'single_contributor'
                }
            
            # Multiple contributors generally indicate collaborative work
            return {
                'contributor_score': max(0, 20 - len(contributors) * 2),
                'contributor_count': len(contributors),
                'pattern': 'collaborative'
            }
            
        except Exception as e:
            return {'contributor_score': 0, 'pattern': 'analysis_error', 'error': str(e)}
    
    def _calculate_bot_score(self, timing: Dict, messages: Dict, contributors: Dict) -> float:
        """Calculate overall bot score based on all analyses"""
        try:
            # Weight different factors
            timing_weight = 0.5
            message_weight = 0.3
            contributor_weight = 0.2
            
            timing_score = timing.get('regularity_score', 0)
            message_score = messages.get('similarity_score', 0)
            contributor_score = contributors.get('contributor_score', 0)
            
            bot_score = (
                timing_score * timing_weight +
                message_score * message_weight +
                contributor_score * contributor_weight
            )
            
            return min(max(bot_score, 0), 100)
            
        except Exception:
            return 50.0  # Default moderate bot score
    
    def _default_authenticity_analysis(self, error: str = None) -> Dict[str, Any]:
        """Return default authenticity analysis"""
        return {
            'timing_analysis': {'regularity_score': 0, 'pattern': 'no_data'},
            'message_analysis': {'similarity_score': 0, 'pattern': 'no_data'},
            'contributor_analysis': {'contributor_score': 0, 'pattern': 'no_data'},
            'bot_score': 3.0,  # Low bot score by default
            'authenticity_score': 97.0,  # High authenticity by default
            'regularity_score': 0,
            'human_like': True,
            'error': error
        }