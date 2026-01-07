"""
Fixed Rankings API Routes for BroskiesHub V3
Provides global, university, and regional ranking endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from typing import List, Dict, Any, Optional
import logging

from database.config import get_db
from database.models.user_profile import UserProfile

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/rankings", tags=["rankings"])

def safe_get_github_streak(user):
    """Safely get github_streak attribute with fallback"""
    try:
        return getattr(user, 'github_streak', None) or user.longest_streak or 0
    except:
        return user.longest_streak or 0

@router.get("/global")
async def get_global_rankings(
    limit: int = Query(50, ge=1, le=100, description="Number of users to return"),
    offset: int = Query(0, ge=0, description="Number of users to skip"),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Get global rankings of all users"""
    try:
        # Get total count
        total_count = db.query(UserProfile).filter(
            and_(
                UserProfile.scan_completed == True,
                UserProfile.overall_score.isnot(None)
            )
        ).count()
        
        # Get ranked users
        users_query = db.query(UserProfile).filter(
            and_(
                UserProfile.scan_completed == True,
                UserProfile.overall_score.isnot(None)
            )
        ).order_by(desc(UserProfile.overall_score)).offset(offset).limit(limit)
        
        users = users_query.all()
        
        rankings = []
        for i, user in enumerate(users, start=offset + 1):
            rankings.append({
                "rank": i,
                "username": user.github_username,
                "name": user.full_name or user.github_username,
                "avatar": user.github_username[:2].upper(),
                "score": float(user.overall_score) if user.overall_score else 0,
                "github_streak": safe_get_github_streak(user),
                "location": user.district or "Global",
                "university": user.university,
                "district": user.district,
                "primary_language": user.primary_language,
                "total_stars": user.total_stars or 0,
                "total_commits": user.total_commits or 0,
                "isCurrentUser": False  # Will be set by frontend based on logged-in user
            })
        
        return {
            "rankings": rankings,
            "total_count": total_count,
            "limit": limit,
            "offset": offset,
            "type": "global"
        }
        
    except Exception as e:
        logger.error(f"Error fetching global rankings: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch global rankings: {str(e)}")

@router.get("/university")
async def get_university_rankings(
    university: Optional[str] = Query(None, description="Filter by specific university"),
    limit: int = Query(50, ge=1, le=100, description="Number of users to return"),
    offset: int = Query(0, ge=0, description="Number of users to skip"),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Get university rankings"""
    try:
        base_query = db.query(UserProfile).filter(
            and_(
                UserProfile.scan_completed == True,
                UserProfile.overall_score.isnot(None),
                UserProfile.university.isnot(None)
            )
        )
        
        if university:
            base_query = base_query.filter(UserProfile.university == university)
        
        # Get total count
        total_count = base_query.count()
        
        # Get ranked users
        users = base_query.order_by(desc(UserProfile.overall_score)).offset(offset).limit(limit).all()
        
        rankings = []
        for i, user in enumerate(users, start=offset + 1):
            rankings.append({
                "rank": i,
                "username": user.github_username,
                "name": user.full_name or user.github_username,
                "avatar": user.github_username[:2].upper(),
                "score": float(user.overall_score) if user.overall_score else 0,
                "github_streak": safe_get_github_streak(user),
                "location": user.university,
                "university": user.university,
                "district": user.district,
                "primary_language": user.primary_language,
                "total_stars": user.total_stars or 0,
                "total_commits": user.total_commits or 0,
                "isCurrentUser": False
            })
        
        return {
            "rankings": rankings,
            "total_count": total_count,
            "limit": limit,
            "offset": offset,
            "type": "university",
            "filter": university
        }
        
    except Exception as e:
        logger.error(f"Error fetching university rankings: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch university rankings: {str(e)}")

@router.get("/regional")
async def get_regional_rankings(
    district: Optional[str] = Query(None, description="Filter by specific district"),
    limit: int = Query(50, ge=1, le=100, description="Number of users to return"),
    offset: int = Query(0, ge=0, description="Number of users to skip"),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Get regional/district rankings"""
    try:
        base_query = db.query(UserProfile).filter(
            and_(
                UserProfile.scan_completed == True,
                UserProfile.overall_score.isnot(None),
                UserProfile.district.isnot(None)
            )
        )
        
        if district:
            base_query = base_query.filter(UserProfile.district == district)
        
        # Get total count
        total_count = base_query.count()
        
        # Get ranked users
        users = base_query.order_by(desc(UserProfile.overall_score)).offset(offset).limit(limit).all()
        
        rankings = []
        for i, user in enumerate(users, start=offset + 1):
            rankings.append({
                "rank": i,
                "username": user.github_username,
                "name": user.full_name or user.github_username,
                "avatar": user.github_username[:2].upper(),
                "score": float(user.overall_score) if user.overall_score else 0,
                "github_streak": safe_get_github_streak(user),
                "location": user.district,
                "university": user.university,
                "district": user.district,
                "primary_language": user.primary_language,
                "total_stars": user.total_stars or 0,
                "total_commits": user.total_commits or 0,
                "isCurrentUser": False
            })
        
        return {
            "rankings": rankings,
            "total_count": total_count,
            "limit": limit,
            "offset": offset,
            "type": "regional",
            "filter": district
        }
        
    except Exception as e:
        logger.error(f"Error fetching regional rankings: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch regional rankings: {str(e)}")

@router.get("/universities")
async def get_universities_list(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Get list of all universities with user counts"""
    try:
        universities = db.query(
            UserProfile.university,
            func.count(UserProfile.id).label('user_count'),
            func.avg(UserProfile.overall_score).label('avg_score'),
            func.max(UserProfile.overall_score).label('max_score')
        ).filter(
            and_(
                UserProfile.scan_completed == True,
                UserProfile.university.isnot(None),
                UserProfile.overall_score.isnot(None)
            )
        ).group_by(UserProfile.university).order_by(desc('avg_score')).all()
        
        university_list = []
        for uni in universities:
            university_list.append({
                "name": uni.university,
                "user_count": uni.user_count,
                "avg_score": float(uni.avg_score) if uni.avg_score else 0,
                "max_score": float(uni.max_score) if uni.max_score else 0
            })
        
        return {
            "universities": university_list,
            "total_universities": len(university_list)
        }
        
    except Exception as e:
        logger.error(f"Error fetching universities list: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch universities list")

@router.get("/districts")
async def get_districts_list(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Get list of all districts with user counts"""
    try:
        districts = db.query(
            UserProfile.district,
            func.count(UserProfile.id).label('user_count'),
            func.avg(UserProfile.overall_score).label('avg_score'),
            func.max(UserProfile.overall_score).label('max_score')
        ).filter(
            and_(
                UserProfile.scan_completed == True,
                UserProfile.district.isnot(None),
                UserProfile.overall_score.isnot(None)
            )
        ).group_by(UserProfile.district).order_by(desc('avg_score')).all()
        
        district_list = []
        for dist in districts:
            district_list.append({
                "name": dist.district,
                "user_count": dist.user_count,
                "avg_score": float(dist.avg_score) if dist.avg_score else 0,
                "max_score": float(dist.max_score) if dist.max_score else 0
            })
        
        return {
            "districts": district_list,
            "total_districts": len(district_list)
        }
        
    except Exception as e:
        logger.error(f"Error fetching districts list: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch districts list")

@router.get("/user/{username}")
async def get_user_rankings(
    username: str,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Get a specific user's rankings across all categories"""
    try:
        user = db.query(UserProfile).filter(UserProfile.github_username == username).first()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if not user.scan_completed or user.overall_score is None:
            raise HTTPException(status_code=400, detail="User profile not completed")
        
        # Get global rank
        global_rank = db.query(func.count(UserProfile.id)).filter(
            and_(
                UserProfile.scan_completed == True,
                UserProfile.overall_score > user.overall_score
            )
        ).scalar() + 1
        
        global_total = db.query(func.count(UserProfile.id)).filter(
            and_(
                UserProfile.scan_completed == True,
                UserProfile.overall_score.isnot(None)
            )
        ).scalar()
        
        # Get university rank (if user has university)
        university_rank = None
        university_total = None
        if user.university:
            university_rank = db.query(func.count(UserProfile.id)).filter(
                and_(
                    UserProfile.scan_completed == True,
                    UserProfile.university == user.university,
                    UserProfile.overall_score > user.overall_score
                )
            ).scalar() + 1
            
            university_total = db.query(func.count(UserProfile.id)).filter(
                and_(
                    UserProfile.scan_completed == True,
                    UserProfile.university == user.university,
                    UserProfile.overall_score.isnot(None)
                )
            ).scalar()
        
        # Get district rank (if user has district)
        district_rank = None
        district_total = None
        if user.district:
            district_rank = db.query(func.count(UserProfile.id)).filter(
                and_(
                    UserProfile.scan_completed == True,
                    UserProfile.district == user.district,
                    UserProfile.overall_score > user.overall_score
                )
            ).scalar() + 1
            
            district_total = db.query(func.count(UserProfile.id)).filter(
                and_(
                    UserProfile.scan_completed == True,
                    UserProfile.district == user.district,
                    UserProfile.overall_score.isnot(None)
                )
            ).scalar()
        
        return {
            "user": {
                "username": user.github_username,
                "name": user.full_name or user.github_username,
                "score": float(user.overall_score),
                "university": user.university,
                "district": user.district
            },
            "rankings": {
                "global": {
                    "rank": global_rank,
                    "total": global_total
                },
                "university": {
                    "rank": university_rank,
                    "total": university_total,
                    "name": user.university
                } if user.university else None,
                "district": {
                    "rank": district_rank,
                    "total": district_total,
                    "name": user.district
                } if user.district else None
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching user rankings for {username}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch user rankings: {str(e)}")

@router.get("/stats")
async def get_ranking_stats(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Get overall ranking statistics"""
    try:
        total_users = db.query(func.count(UserProfile.id)).filter(
            UserProfile.scan_completed == True
        ).scalar()
        
        scored_users = db.query(func.count(UserProfile.id)).filter(
            and_(
                UserProfile.scan_completed == True,
                UserProfile.overall_score.isnot(None)
            )
        ).scalar()
        
        avg_score = db.query(func.avg(UserProfile.overall_score)).filter(
            and_(
                UserProfile.scan_completed == True,
                UserProfile.overall_score.isnot(None)
            )
        ).scalar()
        
        max_score = db.query(func.max(UserProfile.overall_score)).filter(
            UserProfile.scan_completed == True
        ).scalar()
        
        total_universities = db.query(func.count(func.distinct(UserProfile.university))).filter(
            and_(
                UserProfile.scan_completed == True,
                UserProfile.university.isnot(None)
            )
        ).scalar()
        
        total_districts = db.query(func.count(func.distinct(UserProfile.district))).filter(
            and_(
                UserProfile.scan_completed == True,
                UserProfile.district.isnot(None)
            )
        ).scalar()
        
        return {
            "total_users": total_users,
            "scored_users": scored_users,
            "avg_score": float(avg_score) if avg_score else 0,
            "max_score": float(max_score) if max_score else 0,
            "total_universities": total_universities,
            "total_districts": total_districts
        }
        
    except Exception as e:
        logger.error(f"Error fetching ranking stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch ranking stats")