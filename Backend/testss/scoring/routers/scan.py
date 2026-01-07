"""
Repository Scanning Router
Handles comprehensive GitHub profile analysis with behavioral scoring
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import httpx
import asyncio
import time
from datetime import datetime, timedelta
import logging
from config import settings

# Import scoring modules
from scoring.scoring import (
    analyze_commit_behavior,
    calculate_importance_score,
    calculate_social_score,
    calculate_activity_score,
    calculate_overall_score,
    categorize_repository,
    calculate_user_overall_scores
)
from scoring.ai_checker import detect_ai_generated_code

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/scan", tags=["scanning"])

# In-memory storage for scan progress (in production, use Redis or MongoDB)
scan_progress_store = {}
scan_results_store = {}

class ScanRequest(BaseModel):
    username: str
    github_token: Optional[str] = None  # Make token optional for public repo scanning

class ScanProgress(BaseModel):
    scan_id: str
    username: str
    status: str  # "initializing", "fetching_profile", "fetching_repos", "analyzing_commits", "calculating_scores", "completed", "failed"
    progress: int  # 0-100
    current_repo: Optional[str] = None
    total_repos: int = 0
    analyzed_repos: int = 0
    message: str = ""
    estimated_time: Optional[str] = None

class RepositoryAnalysis(BaseModel):
    id: str
    name: str
    full_name: str
    description: Optional[str]
    language: Optional[str]
    stars: int
    forks: int
    watchers: int
    size: int
    created_at: str
    updated_at: str
    pushed_at: Optional[str]
    topics: List[str]
    has_readme: bool
    has_license: bool
    has_issues: bool
    has_wiki: bool
    
    # Behavioral Analysis
    commit_count: int
    commit_velocity: float  # commits per week
    commit_timestamp_variance: float  # standard deviation of commit times
    last_commit_date: Optional[str]
    contributor_count: int
    
    # AI Detection
    ai_probability_score: Optional[float] = 0  # 0-100
    ai_likelihood: Optional[str] = "low"  # low, medium, high
    
    # Scoring
    importance_score: float  # 0-100
    trust_score: float  # 0-100 (behavioral authenticity)
    social_score: float  # 0-100 (watchers + stars weighted)
    activity_score: float  # 0-100 (recency + velocity)
    overall_score: float  # 0-100
    category: str  # "flagship", "significant", "supporting"

class UserProfile(BaseModel):
    username: str
    name: Optional[str]
    bio: Optional[str]
    company: Optional[str]
    location: Optional[str]
    email: Optional[str]
    blog: Optional[str]
    avatar_url: str
    followers: int
    following: int
    public_repos: int
    public_gists: int
    created_at: str
    updated_at: str

class ScanResults(BaseModel):
    scan_id: str
    username: str
    user_profile: UserProfile
    repositories: List[RepositoryAnalysis]
    
    # Categorized repositories
    flagship_repos: List[RepositoryAnalysis]
    significant_repos: List[RepositoryAnalysis]
    supporting_repos: List[RepositoryAnalysis]
    
    # Overall scores
    overall_score: float
    trust_score: float
    collaboration_index: float
    commit_velocity_score: float
    social_signal_score: float
    
    # Summary statistics
    total_stars: int
    total_forks: int
    total_watchers: int
    languages: List[str]
    avg_commit_velocity: float
    
    scan_completed_at: str
    processing_time: float

async def fetch_github_user(username: str, token: Optional[str]) -> Dict[str, Any]:
    """Fetch comprehensive GitHub user profile"""
    async with httpx.AsyncClient() as client:
        headers = {"Accept": "application/vnd.github.v3+json"}
        
        # Use provided token, or fallback to public token, or no auth
        if token:
            headers["Authorization"] = f"token {token}"
        elif settings.GITHUB_PUBLIC_TOKEN:
            headers["Authorization"] = f"token {settings.GITHUB_PUBLIC_TOKEN}"
        
        # Get user profile
        response = await client.get(f"https://api.github.com/users/{username}", headers=headers)
        
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail=f"User {username} not found")
        elif response.status_code == 401:
            raise HTTPException(status_code=401, detail="Invalid GitHub token")
        elif response.status_code == 403:
            raise HTTPException(status_code=403, detail="GitHub API rate limit exceeded. Please authenticate for higher limits.")
        elif response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="GitHub API error")
        
        return response.json()

async def fetch_github_repos(username: str, token: Optional[str]) -> List[Dict[str, Any]]:
    """Fetch all user's GitHub repositories"""
    repos = []
    page = 1
    per_page = 100
    
    async with httpx.AsyncClient() as client:
        headers = {"Accept": "application/vnd.github.v3+json"}
        
        # Use provided token, or fallback to public token, or no auth
        if token:
            headers["Authorization"] = f"token {token}"
        elif settings.GITHUB_PUBLIC_TOKEN:
            headers["Authorization"] = f"token {settings.GITHUB_PUBLIC_TOKEN}"
        
        while True:
            response = await client.get(
                f"https://api.github.com/users/{username}/repos",
                headers=headers,
                params={
                    "page": page, 
                    "per_page": per_page, 
                    "sort": "updated", 
                    "type": "all"  # Changed from "owner" to "all" for public scanning
                }
            )
            
            if response.status_code != 200:
                break
                
            page_repos = response.json()
            if not page_repos:
                break
                
            repos.extend(page_repos)
            page += 1
            
            # Limit to prevent rate limiting and excessive processing
            if len(repos) >= 100:
                break
    
    return repos

async def fetch_repository_commits(repo_full_name: str, token: Optional[str], limit: int = 100) -> List[Dict[str, Any]]:
    """Fetch recent commits for behavioral analysis"""
    commits = []
    
    async with httpx.AsyncClient() as client:
        headers = {"Accept": "application/vnd.github.v3+json"}
        
        # Use provided token, or fallback to public token, or no auth
        if token:
            headers["Authorization"] = f"token {token}"
        elif settings.GITHUB_PUBLIC_TOKEN:
            headers["Authorization"] = f"token {settings.GITHUB_PUBLIC_TOKEN}"
        
        try:
            response = await client.get(
                f"https://api.github.com/repos/{repo_full_name}/commits",
                headers=headers,
                params={"per_page": min(limit, 100)}
            )
            
            if response.status_code == 200:
                commits = response.json()
        except Exception as e:
            logger.warning(f"Error fetching commits for {repo_full_name}: {e}")
    
    return commits

async def fetch_repository_contributors(repo_full_name: str, token: Optional[str]) -> List[Dict[str, Any]]:
    """Fetch repository contributors"""
    contributors = []
    
    async with httpx.AsyncClient() as client:
        headers = {"Accept": "application/vnd.github.v3+json"}
        
        # Use provided token, or fallback to public token, or no auth
        if token:
            headers["Authorization"] = f"token {token}"
        elif settings.GITHUB_PUBLIC_TOKEN:
            headers["Authorization"] = f"token {settings.GITHUB_PUBLIC_TOKEN}"
        
        try:
            response = await client.get(
                f"https://api.github.com/repos/{repo_full_name}/contributors",
                headers=headers,
                params={"per_page": 100}
            )
            
            if response.status_code == 200:
                contributors = response.json()
        except Exception as e:
            logger.warning(f"Error fetching contributors for {repo_full_name}: {e}")
    
    return contributors

async def analyze_repository_comprehensive(repo: Dict[str, Any], token: Optional[str], username: str) -> RepositoryAnalysis:
    """Comprehensive repository analysis with behavioral scoring"""
    
    # Basic repository data
    repo_data = {
        "id": str(repo["id"]),
        "name": repo["name"],
        "full_name": repo["full_name"],
        "description": repo.get("description"),
        "language": repo.get("language"),
        "stars": repo.get("stargazers_count", 0),
        "forks": repo.get("forks_count", 0),
        "watchers": repo.get("watchers_count", 0),
        "size": repo.get("size", 0),
        "created_at": repo["created_at"],
        "updated_at": repo["updated_at"],
        "pushed_at": repo.get("pushed_at"),
        "topics": repo.get("topics", []),
        "has_readme": True,  # Assume true, would need separate API call
        "has_license": bool(repo.get("license")),
        "has_issues": repo.get("has_issues", False),
        "has_wiki": repo.get("has_wiki", False),
    }
    
    # Fetch commits for behavioral analysis
    commits = await fetch_repository_commits(repo["full_name"], token)
    commit_analysis = analyze_commit_behavior(commits)
    
    # Fetch contributors
    contributors = await fetch_repository_contributors(repo["full_name"], token)
    
    # AI Detection Analysis
    ai_analysis = detect_ai_generated_code(repo, commits)
    
    # Calculate scores
    importance_score = calculate_importance_score(repo)
    trust_score = commit_analysis["trust_score"]
    
    # Social score (watchers weighted higher than stars)
    social_score = calculate_social_score(repo_data["watchers"], repo_data["stars"])
    
    # Activity score based on recency and velocity
    activity_score = calculate_activity_score(repo_data["pushed_at"], commit_analysis["velocity"])
    
    # Overall score
    overall_score = calculate_overall_score(importance_score, trust_score, social_score, activity_score)
    
    # Category
    category = categorize_repository(importance_score, trust_score)
    
    # Update repo_data with analysis results
    repo_data.update({
        "commit_count": len(commits),
        "commit_velocity": commit_analysis["velocity"],
        "commit_timestamp_variance": commit_analysis["timestamp_variance"],
        "last_commit_date": commits[0]["commit"]["author"]["date"] if commits else None,
        "contributor_count": len(contributors),
        "ai_probability_score": ai_analysis["ai_probability_score"],
        "ai_likelihood": ai_analysis["likelihood"],
        "importance_score": importance_score,
        "trust_score": trust_score,
        "social_score": social_score,
        "activity_score": activity_score,
        "overall_score": overall_score,
        "category": category
    })
    
    return RepositoryAnalysis(**repo_data)

async def perform_comprehensive_scan(scan_id: str, username: str, github_token: Optional[str]):
    """Perform comprehensive GitHub profile analysis"""
    try:
        # Update progress: Initializing
        scan_progress_store[scan_id] = {
            "scan_id": scan_id,
            "username": username,
            "status": "initializing",
            "progress": 0,
            "message": "Initializing comprehensive scan...",
            "total_repos": 0,
            "analyzed_repos": 0,
            "estimated_time": "Calculating..."
        }
        
        await asyncio.sleep(1)
        
        # Update progress: Fetching user profile
        scan_progress_store[scan_id]["status"] = "fetching_profile"
        scan_progress_store[scan_id]["progress"] = 10
        scan_progress_store[scan_id]["message"] = "Fetching user profile and metadata..."
        
        user_data = await fetch_github_user(username, github_token)
        user_profile = UserProfile(
            username=user_data["login"],
            name=user_data.get("name"),
            bio=user_data.get("bio"),
            company=user_data.get("company"),
            location=user_data.get("location"),
            email=user_data.get("email"),
            blog=user_data.get("blog"),
            avatar_url=user_data["avatar_url"],
            followers=user_data["followers"],
            following=user_data["following"],
            public_repos=user_data["public_repos"],
            public_gists=user_data["public_gists"],
            created_at=user_data["created_at"],
            updated_at=user_data["updated_at"]
        )
        
        # Update progress: Fetching repositories
        scan_progress_store[scan_id]["status"] = "fetching_repos"
        scan_progress_store[scan_id]["progress"] = 20
        scan_progress_store[scan_id]["message"] = "Fetching repositories..."
        
        repos = await fetch_github_repos(username, github_token)
        total_repos = len(repos)
        
        scan_progress_store[scan_id]["total_repos"] = total_repos
        
        # Estimate time (3 seconds per repo for comprehensive analysis)
        estimated_seconds = total_repos * 3
        estimated_time = f"{estimated_seconds // 60}m {estimated_seconds % 60}s" if estimated_seconds > 60 else f"{estimated_seconds}s"
        scan_progress_store[scan_id]["estimated_time"] = estimated_time
        
        # Update progress: Analyzing repositories
        scan_progress_store[scan_id]["status"] = "analyzing_commits"
        scan_progress_store[scan_id]["progress"] = 30
        scan_progress_store[scan_id]["message"] = f"Analyzing {total_repos} repositories with behavioral scoring..."
        
        analyzed_repos = []
        
        for i, repo in enumerate(repos):
            # Update current repository
            scan_progress_store[scan_id]["current_repo"] = repo["name"]
            scan_progress_store[scan_id]["analyzed_repos"] = i
            scan_progress_store[scan_id]["progress"] = 30 + int((i / total_repos) * 60)
            scan_progress_store[scan_id]["message"] = f"Analyzing '{repo['name']}' - commit behavior and scoring..."
            
            # Perform comprehensive analysis
            analysis = await analyze_repository_comprehensive(repo, github_token, username)
            analyzed_repos.append(analysis)
        
        # Update progress: Calculating final scores
        scan_progress_store[scan_id]["status"] = "calculating_scores"
        scan_progress_store[scan_id]["progress"] = 90
        scan_progress_store[scan_id]["message"] = "Calculating overall scores and categorizing repositories..."
        
        # Categorize repositories
        flagship_repos = [repo for repo in analyzed_repos if repo.category == "flagship"]
        significant_repos = [repo for repo in analyzed_repos if repo.category == "significant"]
        supporting_repos = [repo for repo in analyzed_repos if repo.category == "supporting"]
        
        # Calculate overall scores
        user_scores = calculate_user_overall_scores(analyzed_repos)
        
        overall_score = user_scores["overall_score"]
        trust_score = user_scores["trust_score"]
        collaboration_index = user_scores["collaboration_index"]
        commit_velocity_score = user_scores["commit_velocity_score"]
        social_signal_score = user_scores["social_signal_score"]
        
        # Create summary statistics
        total_stars = sum(repo.stars for repo in analyzed_repos)
        total_forks = sum(repo.forks for repo in analyzed_repos)
        total_watchers = sum(repo.watchers for repo in analyzed_repos)
        languages = list(set(repo.language for repo in analyzed_repos if repo.language))
        avg_commit_velocity = sum(repo.commit_velocity for repo in analyzed_repos) / len(analyzed_repos) if analyzed_repos else 0
        
        # Store results
        scan_results_store[scan_id] = ScanResults(
            scan_id=scan_id,
            username=username,
            user_profile=user_profile,
            repositories=analyzed_repos,
            flagship_repos=flagship_repos,
            significant_repos=significant_repos,
            supporting_repos=supporting_repos,
            overall_score=overall_score,
            trust_score=trust_score,
            collaboration_index=collaboration_index,
            commit_velocity_score=commit_velocity_score,
            social_signal_score=social_signal_score,
            total_stars=total_stars,
            total_forks=total_forks,
            total_watchers=total_watchers,
            languages=languages,
            avg_commit_velocity=avg_commit_velocity,
            scan_completed_at=datetime.utcnow().isoformat(),
            processing_time=time.time() - float(scan_id.split("_")[-1])
        )
        
        # Update progress: Completed
        scan_progress_store[scan_id]["status"] = "completed"
        scan_progress_store[scan_id]["progress"] = 100
        scan_progress_store[scan_id]["analyzed_repos"] = total_repos
        scan_progress_store[scan_id]["message"] = "Comprehensive analysis completed successfully!"
        
    except Exception as e:
        logger.error(f"Comprehensive scan failed for {username}: {e}")
        scan_progress_store[scan_id]["status"] = "failed"
        scan_progress_store[scan_id]["message"] = f"Scan failed: {str(e)}"

@router.post("/analyze")
async def analyze_github_profile(scan_request: ScanRequest, background_tasks: BackgroundTasks):
    """
    Comprehensive GitHub profile analysis with behavioral scoring
    
    This single endpoint performs:
    1. User profile fetching
    2. Repository discovery and analysis
    3. Commit behavior analysis (velocity, timestamp variance)
    4. Trust scoring (bot detection)
    5. Repository categorization (flagship, significant, supporting)
    6. Overall scoring with weighted metrics
    """
    
    # Generate scan ID
    scan_id = f"scan_{scan_request.username}_{int(time.time())}"
    
    # Start background comprehensive scan
    background_tasks.add_task(
        perform_comprehensive_scan,
        scan_id,
        scan_request.username,
        scan_request.github_token
    )
    
    return {
        "scan_id": scan_id,
        "status": "started",
        "message": f"Comprehensive analysis started for {scan_request.username}",
        "estimated_time": "Calculating..."
    }

@router.get("/progress/{scan_id}")
async def get_scan_progress(scan_id: str):
    """Get real-time scan progress"""
    if scan_id not in scan_progress_store:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    return scan_progress_store[scan_id]

@router.get("/results/{scan_id}")
async def get_scan_results(scan_id: str):
    """Get comprehensive scan results"""
    if scan_id not in scan_results_store:
        if scan_id in scan_progress_store:
            progress = scan_progress_store[scan_id]
            if progress["status"] == "completed":
                raise HTTPException(status_code=500, detail="Results not available")
            else:
                raise HTTPException(status_code=202, detail="Scan still in progress")
        else:
            raise HTTPException(status_code=404, detail="Scan not found")
    
    return scan_results_store[scan_id]

@router.delete("/cleanup/{scan_id}")
async def cleanup_scan(scan_id: str):
    """Clean up scan data"""
    scan_progress_store.pop(scan_id, None)
    scan_results_store.pop(scan_id, None)
    return {"message": "Scan data cleaned up"}