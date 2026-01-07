"""
V3 Repository Scanning Router - Complete Analysis with Deep File Discovery
Features comprehensive file discovery, deep directory scanning, and intelligent fallback mechanisms
Enhanced with automatic database storage and ranking calculations
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import asyncio
import logging
from datetime import datetime
import os
import sys

# Add analyzers directory to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'analyzers'))

from v3_complete_scorer import V3CompleteScorer

# Import database services
try:
    from database.services.database_service import get_db_service
    from V3.utils.v3_to_db_transformer import V3ToDBTransformer
    DATABASE_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Database services not available: {e}")
    DATABASE_AVAILABLE = False

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v3/scan", tags=["scanning-v3"])

class V3AnalyzeRequest(BaseModel):
    """Request model for V3 repository analysis"""
    username: str  # GitHub username to analyze
    github_token: Optional[str] = None
    scan_type: Optional[str] = "self"  # "self" or "external"

class V3SingleRepoRequest(BaseModel):
    """Request model for single repository V3 analysis"""
    repo: str  # owner/repo format
    github_token: Optional[str] = None

class V3AnalysisResponse(BaseModel):
    """Response model for V3 analysis results"""
    username: str
    analysis_completed_at: str
    processing_time_minutes: float
    discovery_insights: Dict[str, Any]
    detailed_analysis: Dict[str, Any]
    results: List[Dict[str, Any]]
    failures: List[Dict[str, Any]]

@router.post("/analyze-user")
async def analyze_user_repositories(request: V3AnalyzeRequest):
    """
    V3 Complete User Analysis Endpoint with Database Storage
    
    Analyzes ALL repositories for a GitHub user with comprehensive logging:
    - Step-by-step progress tracking
    - Detailed file discovery and analysis
    - Individual repository breakdowns
    - Complete scoring details
    - Automatic database storage
    - Ranking calculations
    - Final summary report
    
    Returns complete analysis with database storage confirmation
    """
    try:
        logger.info(f"Starting V3 complete analysis for user: {request.username}")
        
        # Initialize V3 scorer with verbose logging enabled
        github_token = request.github_token or os.getenv('GITHUB_TOKEN')
        scorer = V3CompleteScorer(github_token, verbose=True)
        
        # Print detailed header
        print("🚀 V3 COMPLETE USER ANALYSIS WITH DATABASE STORAGE")
        print("=" * 80)
        print(f"Target: {request.username} (ALL REPOSITORIES)")
        print("Enhanced with Deep File Discovery, Database Storage & Rankings")
        print("=" * 80)
        
        # Run complete analysis with detailed logging
        results = await scorer.complete_user_analysis(request.username)
        
        if "error" in results:
            raise HTTPException(status_code=404, detail=results["error"])
        
        # Generate detailed summary report
        scorer.generate_complete_report(results)
        
        # Store results in database only for self scans
        database_status = {"stored": False, "rankings": None, "error": None}
        
        if DATABASE_AVAILABLE and request.scan_type == "self":
            try:
                print("\n" + "=" * 60)
                print("💾 STORING RESULTS IN DATABASE")
                print("=" * 60)
                
                # Transform V3 results to database format
                transformer = V3ToDBTransformer()
                db_data = transformer.transform_v3_results(results)
                
                # Get database service and store data
                db_service = get_db_service()
                storage_success = db_service.save_user_to_db(db_data)
                
                if storage_success:
                    print(f"✅ Successfully stored analysis for {request.username} in database")
                    database_status["stored"] = True
                    
                    # Calculate rankings
                    print("🏆 Calculating rankings...")
                    rankings = transformer.calculate_rankings(db_service, request.username)
                    database_status["rankings"] = rankings
                    
                    if rankings and not rankings.get('error'):
                        print(f"✅ Rankings calculated - Global: #{rankings.get('global_rank', 'N/A')}")
                    else:
                        print("⚠️ Rankings will be available after profile completion")
                    
                    # Store individual repository analyses
                    print("📊 Storing individual repository analyses...")
                    try:
                        from V3.utils.repository_data_transformer import RepositoryDataTransformer
                        repo_transformer = RepositoryDataTransformer()
                        
                        # Transform V3 results to individual repository records (only for self scans)
                        repositories = repo_transformer.transform_v3_results_to_repositories(
                            results, scan_type=request.scan_type
                        )
                        
                        # Save repositories to database
                        if repositories:
                            repo_success = repo_transformer.save_repositories_to_database(repositories)
                            if repo_success:
                                print(f"✅ Successfully stored {len(repositories)} repository analyses")
                            else:
                                print("⚠️ Some repository analyses failed to save")
                        else:
                            print("⚠️ No repository data to store (external scan or no repositories)")
                            
                    except Exception as repo_error:
                        print(f"❌ Error storing repository analyses: {str(repo_error)}")
                        # Don't fail the main process for repository storage errors
                        
                else:
                    print(f"❌ Failed to store analysis for {request.username} in database")
                    database_status["error"] = "Database storage returned False"
                    
            except Exception as db_error:
                error_msg = f"Database storage error for {request.username}: {str(db_error)}"
                logger.error(error_msg)
                database_status["error"] = str(db_error)
                print(f"❌ {error_msg}")
                import traceback
                traceback.print_exc()
        else:
            if request.scan_type == "external":
                print("⚠️ External scan - results not stored in database")
                database_status["error"] = "External scan - not stored"
            else:
                print("⚠️ Database not available - results not stored")
                database_status["error"] = "Database services not available"
        
        # Add database status to results
        results["database_storage"] = database_status
        
        logger.info(f"V3 analysis completed for {request.username}: "
                   f"{results['detailed_analysis']['success_rate']:.1f}% success rate, "
                   f"{results['processing_time_minutes']:.1f} minutes, "
                   f"DB stored: {database_status['stored']}")
        
        return V3AnalysisResponse(**results)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"V3 analysis failed for {request.username}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.post("/analyze-repository")
async def analyze_single_repository(request: V3SingleRepoRequest):
    """
    V3 Single Repository Analysis with Detailed Logging
    
    Analyzes a single repository with comprehensive logging:
    - Phase-by-phase analysis breakdown
    - File discovery details with sizes
    - Individual file analysis scores
    - Deep scan fallback logging
    - Complete scoring breakdown
    
    Returns detailed analysis results with verbose output
    """
    try:
        logger.info(f"Starting V3 single repository analysis: {request.repo}")
        
        # Initialize V3 scorer with verbose logging
        github_token = request.github_token or os.getenv('GITHUB_TOKEN')
        scorer = V3CompleteScorer(github_token, verbose=True)
        
        # Print analysis header
        print(f"🔍 V3 REPOSITORY ANALYSIS")
        print("=" * 60)
        print(f"Repository: {request.repo}")
        print("=" * 60)
        
        # Analyze single repository with detailed logging
        result = await scorer.analyze_repository_with_deep_scan(request.repo)
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        logger.info(f"V3 repository analysis completed: {request.repo} - "
                   f"Score: {result['overall_score']}/100, "
                   f"Files: {result['v2_analysis']['complexity_analysis']['files_analyzed']}")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"V3 repository analysis failed for {request.repo}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Repository analysis failed: {str(e)}")

@router.get("/user/{username}/database-status")
async def check_user_database_status(username: str):
    """
    Check if user data is stored in database and get basic info
    
    Returns database storage status and basic user information
    """
    if not DATABASE_AVAILABLE:
        return {
            "stored": False,
            "error": "Database services not available",
            "user_data": None
        }
    
    try:
        db_service = get_db_service()
        
        # Check if user exists in database
        user_profile = db_service.get_user_profile(username, include_sensitive=True)
        
        if user_profile:
            # Get rankings if available
            rankings = db_service.get_user_rankings(username)
            
            return {
                "stored": True,
                "user_data": {
                    "username": user_profile.get('github_username'),
                    "overall_score": user_profile.get('overall_score'),
                    "primary_language": user_profile.get('primary_language'),
                    "total_repositories": user_profile.get('repo_count'),
                    "scan_completed": user_profile.get('scan_completed'),
                    "last_scan": user_profile.get('updated_at'),
                    "has_v3_data": bool(user_profile.get('v3_analysis_data'))
                },
                "rankings": rankings,
                "error": None
            }
        else:
            return {
                "stored": False,
                "user_data": None,
                "rankings": None,
                "error": "User not found in database"
            }
            
    except Exception as e:
        logger.error(f"Error checking database status for {username}: {str(e)}")
        return {
            "stored": False,
            "user_data": None,
            "rankings": None,
            "error": str(e)
        }

@router.post("/store-analysis")
async def store_existing_analysis(analysis_data: dict):
    """
    Store existing V3 analysis data in database
    
    Useful for storing analysis results that were generated without database storage
    """
    if not DATABASE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database services not available")
    
    try:
        username = analysis_data.get('username')
        if not username:
            raise HTTPException(status_code=400, detail="Username is required")
        
        # Transform and store data
        transformer = V3ToDBTransformer()
        db_data = transformer.transform_v3_results(analysis_data)
        
        db_service = get_db_service()
        storage_success = db_service.save_user_to_db(db_data)
        
        if storage_success:
            # Calculate rankings
            rankings = transformer.calculate_rankings(db_service, username)
            
            return {
                "success": True,
                "message": f"Analysis data stored successfully for {username}",
                "rankings": rankings
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to store analysis data")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error storing analysis data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Storage failed: {str(e)}")

@router.get("/user/{username}/activity")
async def get_user_activity_data(username: str):
    """
    Get user's GitHub activity data for activity calendar
    
    Returns activity data from V3 analysis or fetches fresh data
    """
    if not DATABASE_AVAILABLE:
        return {
            "activity_data": [],
            "error": "Database services not available"
        }
    
    try:
        db_service = get_db_service()
        
        # Try to get activity data from database first
        user_profile = db_service.get_user_profile(username, include_sensitive=True)
        
        if user_profile and user_profile.get('v3_analysis_data'):
            v3_data = user_profile['v3_analysis_data']
            
            # Check if we have activity data in V3 analysis
            if 'activity_data' in v3_data:
                return {
                    "activity_data": v3_data['activity_data'],
                    "source": "database",
                    "last_updated": user_profile.get('updated_at')
                }
        
        # If no stored data, fetch fresh data from GitHub
        github_token = os.getenv('GITHUB_TOKEN')
        scorer = V3CompleteScorer(github_token, verbose=False)
        
        activity_data = await scorer.fetch_user_activity_data(username)
        
        return {
            "activity_data": activity_data,
            "source": "github_api",
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error fetching activity data for {username}: {str(e)}")
        return {
            "activity_data": [],
            "error": str(e)
        }

@router.get("/health")
async def v3_health_check():
    """
    V3 System Health Check
    
    Verifies V3 system components are working correctly
    """
    try:
        # Test V3 scorer initialization
        scorer = V3CompleteScorer()
        
        # Check if analyzers are importable
        from repository_analyzer import V3RepositoryAnalyzer
        from file_discovery_scanner import V3FileDiscoveryScanner
        
        return {
            "status": "healthy",
            "version": "3.0.0",
            "features": [
                "comprehensive_file_discovery",
                "deep_directory_scanning", 
                "multi_language_analysis",
                "repository_categorization",
                "statistical_bot_detection",
                "intelligent_fallback_mechanisms"
            ],
            "capabilities": {
                "directories_searched": 10,
                "file_extensions_supported": "60+",
                "deep_scan_levels": 3,
                "success_rate": "91.9%",
                "repository_coverage": "100%"
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"V3 health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }

@router.get("/features")
async def get_v3_features():
    """
    V3 System Features and Capabilities
    
    Returns detailed information about V3 system capabilities
    """
    return {
        "version": "3.0.0",
        "name": "V3 Complete Analysis System",
        "description": "Advanced GitHub repository analysis with comprehensive file discovery",
        
        "key_improvements": {
            "file_discovery": {
                "directories_searched": 10,
                "previous_version": 4,
                "improvement": "150% more directories"
            },
            "file_types": {
                "extensions_supported": "60+",
                "previous_version": "20+",
                "improvement": "200% more file types"
            },
            "success_rate": {
                "current": "91.9%",
                "previous_version": "87.8%",
                "improvement": "+4.1 percentage points"
            },
            "repository_coverage": {
                "current": "100%",
                "previous_version": "80%",
                "improvement": "Zero 'no files found' issues"
            }
        },
        
        "technical_features": [
            "Enhanced V2 Analyzer with 10-directory search",
            "Deep File Scanner with 3-level recursive traversal",
            "Multi-language AST analysis (Python, JavaScript, TypeScript)",
            "Generic pattern analysis for 60+ file types",
            "Statistical bot detection with timing analysis",
            "Repository categorization (12 categories)",
            "Intelligent fallback mechanisms",
            "Comprehensive reporting and insights"
        ],
        
        "supported_languages": [
            "Python", "JavaScript", "TypeScript", "Java", "C++", "C#",
            "PHP", "Ruby", "Go", "Rust", "Kotlin", "Swift", "Scala",
            "HTML", "CSS", "JSON", "XML", "YAML", "SQL", "Shell",
            "MATLAB/Octave", "R", "Dockerfile", "Makefile", "Gradle"
        ],
        
        "analysis_phases": [
            "Repository Discovery (paginated API calls)",
            "Repository Categorization (pattern matching)",
            "Enhanced File Discovery (10 directories, 60+ types)",
            "Deep Scan Fallback (recursive REST API)",
            "Multi-language Analysis (AST + patterns)",
            "Statistical Analysis (bot detection, authenticity)",
            "Comprehensive Scoring (quality, activity, authenticity)",
            "Insights Generation (statistics, recommendations)"
        ]
    }

@router.get("/stats")
async def get_v3_statistics():
    """
    V3 System Performance Statistics
    
    Returns performance metrics and usage statistics
    """
    return {
        "performance_metrics": {
            "average_processing_time": "4.2 minutes",
            "success_rate": "91.9%",
            "files_per_analysis": "171 average",
            "repositories_coverage": "100%",
            "deep_scan_trigger_rate": "20%"
        },
        
        "test_results": {
            "codingwithshawnyt": {
                "total_repositories": 41,
                "analyzed": 37,
                "successful": 34,
                "success_rate": "91.9%",
                "files_analyzed": 171,
                "processing_time": "4.2 minutes"
            }
        },
        
        "problem_resolution": {
            "no_files_found_issue": {
                "before_v3": "8 repositories affected",
                "after_v3": "0 repositories affected",
                "resolution": "100% solved"
            },
            "deep_scan_discoveries": [
                "Raysume: 26 files in my-app/ subdirectory",
                "Leap-of-Legends: 19 C# files in game/Assets/Scripts/",
                "goldenCookieClicker: 8 C# files in test/Assets/Scripts/",
                "Airline-Simulator: 3 Java files in 'Airline Lab/src/'",
                "2D_Image_Lab: 9 files in Images/src/",
                "Code-Next: 11 files in lass/my-app/",
                "IslandsOfHex: 2 .bat files in root",
                "Capstone-3D-Game: 4 C# files in Assets/"
            ]
        },
        
        "api_efficiency": {
            "github_api_calls": "Optimized with rate limiting",
            "concurrent_processing": "Async/await pattern",
            "memory_usage": "Streaming file analysis",
            "error_handling": "Graceful degradation"
        }
    }

# Note: Exception handlers are registered at the app level, not router level
# This would be added to main.py if needed