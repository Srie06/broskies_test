"""
Repository Scoring System
Handles comprehensive scoring algorithms for GitHub repositories
"""

import statistics
from datetime import datetime, timedelta
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


def analyze_commit_behavior(commits: List[Dict[str, Any]]) -> Dict[str, float]:
    """Analyze commit behavior for authenticity scoring"""
    if not commits:
        return {"velocity": 0, "timestamp_variance": 0, "trust_score": 0}
    
    # Extract commit timestamps
    timestamps = []
    for commit in commits:
        try:
            commit_date = commit["commit"]["author"]["date"]
            timestamp = datetime.fromisoformat(commit_date.replace('Z', '+00:00'))
            timestamps.append(timestamp)
        except (KeyError, ValueError):
            continue
    
    if len(timestamps) < 2:
        return {"velocity": 0, "timestamp_variance": 0, "trust_score": 50}
    
    # Calculate velocity (commits per week)
    timestamps.sort()
    time_span = (timestamps[-1] - timestamps[0]).total_seconds()
    weeks = max(time_span / (7 * 24 * 3600), 1)  # At least 1 week
    velocity = len(timestamps) / weeks
    
    # Calculate timestamp variance (detect bot behavior)
    # Convert to hours of day for analysis
    hours_of_day = [ts.hour + ts.minute/60 for ts in timestamps]
    
    # Calculate variance in commit timing
    if len(hours_of_day) > 1:
        timestamp_variance = statistics.stdev(hours_of_day)
    else:
        timestamp_variance = 0
    
    # Calculate trust score based on human-like behavior
    trust_score = 100
    
    # Penalize for bot-like patterns
    if velocity > 50:  # More than 50 commits per week
        trust_score -= 30
    
    if timestamp_variance < 1:  # Very consistent timing (bot-like)
        trust_score -= 40
    
    # Check for bulk upload patterns (many commits in short time)
    if len(timestamps) > 10:
        # Check if more than 50% of commits happened within 1 hour
        time_diffs = [(timestamps[i+1] - timestamps[i]).total_seconds() for i in range(len(timestamps)-1)]
        short_intervals = sum(1 for diff in time_diffs if diff < 3600)  # Less than 1 hour
        if short_intervals / len(time_diffs) > 0.5:
            trust_score -= 25
    
    trust_score = max(0, min(100, trust_score))
    
    return {
        "velocity": velocity,
        "timestamp_variance": timestamp_variance,
        "trust_score": trust_score
    }


def calculate_importance_score(repo: Dict[str, Any]) -> float:
    """Calculate repository importance score based on multiple factors"""
    score = 0
    
    # Basic metrics (40 points)
    stars = repo.get("stargazers_count", 0)
    forks = repo.get("forks_count", 0)
    watchers = repo.get("watchers_count", 0)
    size = repo.get("size", 0)
    
    # Stars (max 15 points)
    score += min(15, stars * 0.5)
    
    # Forks (max 10 points) - indicates utility
    score += min(10, forks * 1.0)
    
    # Watchers (max 15 points) - weighted higher than stars
    score += min(15, watchers * 2.0)
    
    # Repository features (30 points)
    if repo.get("description"):
        score += 5
    if repo.get("topics", []):
        score += 5
    if repo.get("has_wiki"):
        score += 5
    if repo.get("has_issues"):
        score += 5
    if not repo.get("fork", False):  # Original repository
        score += 10
    
    # Activity (30 points)
    try:
        updated_at = datetime.fromisoformat(repo["updated_at"].replace('Z', '+00:00'))
        days_since_update = (datetime.now(updated_at.tzinfo) - updated_at).days
        
        if days_since_update < 30:
            score += 15  # Very recent
        elif days_since_update < 90:
            score += 10  # Recent
        elif days_since_update < 365:
            score += 5   # Somewhat recent
        # No points for older repositories
        
        # Size indicates development effort
        if size > 1000:
            score += 10
        elif size > 100:
            score += 5
        
    except (KeyError, ValueError):
        pass
    
    return min(100, score)


def calculate_social_score(watchers: int, stars: int) -> float:
    """Calculate social score based on watchers and stars"""
    # Watchers weighted higher than stars
    social_score = min(100, (watchers * 4 + stars * 1) / 10)
    return social_score


def calculate_activity_score(pushed_at: str, commit_velocity: float) -> float:
    """Calculate activity score based on recency and velocity"""
    activity_score = 50  # Base score
    
    if pushed_at:
        try:
            last_push = datetime.fromisoformat(pushed_at.replace('Z', '+00:00'))
            days_since_push = (datetime.now(last_push.tzinfo) - last_push).days
            
            if days_since_push < 30:
                activity_score += 30
            elif days_since_push < 90:
                activity_score += 20
            elif days_since_push < 365:
                activity_score += 10
            else:
                activity_score -= 20  # Legacy penalty
        except (ValueError, TypeError):
            pass
    
    # Add velocity bonus
    velocity_bonus = min(20, commit_velocity * 2)
    activity_score += velocity_bonus
    activity_score = max(0, min(100, activity_score))
    
    return activity_score


def calculate_overall_score(importance_score: float, trust_score: float, 
                          social_score: float, activity_score: float) -> float:
    """Calculate overall repository score with weighted metrics"""
    overall_score = (
        importance_score * 0.3 +
        trust_score * 0.2 +
        social_score * 0.2 +
        activity_score * 0.3
    )
    return overall_score


def categorize_repository(importance_score: float, trust_score: float) -> str:
    """Categorize repository based on importance and trust scores"""
    combined_score = (importance_score * 0.7) + (trust_score * 0.3)
    
    if combined_score >= 70:
        return "flagship"
    elif combined_score >= 40:
        return "significant"
    else:
        return "supporting"


def calculate_user_overall_scores(analyzed_repos: List[Any]) -> Dict[str, float]:
    """Calculate overall user scores based on all repositories"""
    if not analyzed_repos:
        return {
            "overall_score": 0,
            "trust_score": 0,
            "collaboration_index": 0,
            "commit_velocity_score": 0,
            "social_signal_score": 0
        }
    
    # Categorize repositories
    flagship_repos = [repo for repo in analyzed_repos if repo.category == "flagship"]
    significant_repos = [repo for repo in analyzed_repos if repo.category == "significant"]
    supporting_repos = [repo for repo in analyzed_repos if repo.category == "supporting"]
    
    # Overall score weighted by category
    flagship_weight = 0.5
    significant_weight = 0.3
    supporting_weight = 0.2
    
    flagship_avg = sum(repo.overall_score for repo in flagship_repos) / len(flagship_repos) if flagship_repos else 0
    significant_avg = sum(repo.overall_score for repo in significant_repos) / len(significant_repos) if significant_repos else 0
    supporting_avg = sum(repo.overall_score for repo in supporting_repos) / len(supporting_repos) if supporting_repos else 0
    
    overall_score = (
        flagship_avg * flagship_weight +
        significant_avg * significant_weight +
        supporting_avg * supporting_weight
    )
    
    # Trust score (average of all repositories)
    trust_score = sum(repo.trust_score for repo in analyzed_repos) / len(analyzed_repos)
    
    # Collaboration index (would need PR data - placeholder for now)
    collaboration_index = min(100, (len(flagship_repos) + len(significant_repos)) * 10)
    
    # Commit velocity score
    commit_velocity_score = sum(repo.commit_velocity for repo in analyzed_repos) / len(analyzed_repos)
    commit_velocity_score = min(100, commit_velocity_score * 5)
    
    # Social signal score
    social_signal_score = sum(repo.social_score for repo in analyzed_repos) / len(analyzed_repos)
    
    return {
        "overall_score": overall_score,
        "trust_score": trust_score,
        "collaboration_index": collaboration_index,
        "commit_velocity_score": commit_velocity_score,
        "social_signal_score": social_signal_score
    }