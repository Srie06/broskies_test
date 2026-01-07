"""
Language and Tech Stack API Routes for BroskiesHub V3
Provides endpoints for fetching user language statistics and tech stack data
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime

from database.config import get_db
from database.models.user_profile import UserProfile
from database.services.database_service import DatabaseService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/language", tags=["Language & Tech Stack"])

@router.get("/stats/{username}")
async def get_user_language_stats(
    username: str,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get language statistics for a specific user with enhanced data calculation
    """
    try:
        user = db.query(UserProfile).filter(UserProfile.github_username == username).first()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if not user.scan_completed:
            raise HTTPException(status_code=400, detail="User scan not completed")
        
        # Extract language data from JSONB
        languages = user.get_languages()
        
        # Calculate enhanced statistics from V3 data
        v3_data = user.v3_analysis_data.get('v3_analysis_data', {}) if user.v3_analysis_data else {}
        
        # Get discovery insights for better statistics
        insights = v3_data.get('discovery_insights', {})
        size_stats = insights.get('size_stats', {})
        
        # Calculate total files and lines more accurately
        total_files = user.total_files or 0
        total_lines = 0
        language_count = len(languages)
        
        # Calculate total lines from language data
        for lang in languages:
            total_lines += lang.get('total_lines', 0)
        
        # If we don't have line count, estimate from repository sizes
        if total_lines == 0 and size_stats.get('total_size_kb', 0) > 0:
            total_size_kb = size_stats['total_size_kb']
            # Average estimate: 25 lines per KB across all languages
            total_lines = int(total_size_kb * 25)
        
        # Update user record with calculated values if they're missing
        if user.total_lines == 0 and total_lines > 0:
            user.total_lines = total_lines
            db.commit()
        
        # Get tech stack data from repositories
        repositories = user.get_repositories()
        tech_stack = extract_tech_stack(repositories)
        
        # Calculate tech stack count
        tech_stack_count = (
            len(tech_stack.get('frontend', [])) + 
            len(tech_stack.get('backend', [])) + 
            len(tech_stack.get('ml', []))
        )
        
        # Process language data for frontend compatibility
        language_stats = []
        for lang in languages:
            language_stats.append({
                'name': lang.get('name', 'Unknown'),
                'percentage': float(lang.get('percentage', 0)),
                'color': get_language_color(lang.get('name', 'Unknown')),
                'files': lang.get('file_count', 0),  # Map file_count to files
                'lines': lang.get('total_lines', 0)  # Map total_lines to lines
            })
        
        # Sort by percentage descending
        language_stats.sort(key=lambda x: x['percentage'], reverse=True)
        
        return {
            'username': username,
            'statistics': {
                'total_files': total_files,
                'total_lines': total_lines,
                'languages_used': language_count,
                'tech_stack_count': tech_stack_count
            },
            'languages': language_stats,  # Use processed language_stats instead of raw languages
            'tech_stack': tech_stack,
            'last_updated': user.updated_at.isoformat() if user.updated_at else None,
            'data_source': 'v3_analysis' if v3_data else 'basic_profile'
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching language stats for {username}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/global-stats")
async def get_global_language_stats(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get global language statistics across all users
    """
    try:
        # Get language distribution across all users
        result = db.execute(text("""
            SELECT 
                primary_language,
                COUNT(*) as user_count,
                AVG(overall_score) as avg_score,
                SUM(total_files) as total_files,
                SUM(total_lines) as total_lines
            FROM user_profiles 
            WHERE scan_completed = true 
                AND primary_language IS NOT NULL
            GROUP BY primary_language
            ORDER BY user_count DESC
            LIMIT :limit
        """), {"limit": limit})
        
        languages = []
        for row in result:
            languages.append({
                'name': row.primary_language,
                'user_count': row.user_count,
                'avg_score': float(row.avg_score) if row.avg_score else 0,
                'total_files': row.total_files or 0,
                'total_lines': row.total_lines or 0,
                'color': get_language_color(row.primary_language)
            })
        
        # Get total statistics
        total_stats = db.execute(text("""
            SELECT 
                COUNT(*) as total_users,
                SUM(total_files) as total_files,
                SUM(total_lines) as total_lines,
                COUNT(DISTINCT primary_language) as unique_languages
            FROM user_profiles 
            WHERE scan_completed = true
        """)).first()
        
        return {
            'global_statistics': {
                'total_users': total_stats.total_users,
                'total_files': total_stats.total_files or 0,
                'total_lines': total_stats.total_lines or 0,
                'unique_languages': total_stats.unique_languages
            },
            'languages': languages,
            'last_updated': datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error fetching global language stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/tech-stack/{username}")
async def get_user_tech_stack(
    username: str,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get detailed tech stack analysis for a specific user
    """
    try:
        user = db.query(UserProfile).filter(UserProfile.github_username == username).first()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if not user.scan_completed:
            raise HTTPException(status_code=400, detail="User scan not completed")
        
        # Extract repositories and analyze tech stack
        repositories = user.get_repositories()
        tech_stack = extract_detailed_tech_stack(repositories)
        
        return {
            'username': username,
            'tech_stack': tech_stack,
            'repository_count': len(repositories),
            'last_updated': user.updated_at.isoformat() if user.updated_at else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching tech stack for {username}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

def get_language_color(language: str) -> str:
    """
    Get color for programming language
    """
    colors = {
        'JavaScript': '#F7DF1E',
        'Python': '#3776AB',
        'TypeScript': '#3178C6',
        'HTML': '#E34F26',
        'CSS': '#1572B6',
        'Java': '#ED8B00',
        'C++': '#00599C',
        'C': '#A8B9CC',
        'C#': '#239120',
        'PHP': '#777BB4',
        'Ruby': '#CC342D',
        'Go': '#00ADD8',
        'Rust': '#000000',
        'Swift': '#FA7343',
        'Kotlin': '#0095D5',
        'Dart': '#0175C2',
        'Shell': '#89E051',
        'PowerShell': '#012456',
        'Dockerfile': '#384D54',
        'YAML': '#CB171E',
        'JSON': '#000000',
        'Markdown': '#083FA1',
        'SQL': '#336791',
        'R': '#276DC3',
        'MATLAB': '#E16737',
        'Scala': '#DC322F',
        'Perl': '#39457E',
        'Lua': '#2C2D72',
        'Haskell': '#5E5086',
        'Clojure': '#5881D8',
        'Elixir': '#6E4A7E',
        'Erlang': '#B83998',
        'F#': '#B845FC',
        'OCaml': '#3BE133',
        'Vim script': '#199F4B',
        'Assembly': '#6E4C13',
        'Makefile': '#427819',
        'CMake': '#DA3434',
        'Jupyter Notebook': '#DA5B0B'
    }
    return colors.get(language, '#6B7280')  # Default gray color

def extract_tech_stack(repositories: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """
    Extract tech stack from repositories with enhanced detection
    """
    frontend_techs = set()
    backend_techs = set()
    ml_techs = set()
    
    # Enhanced technology detection keywords
    frontend_keywords = {
        'react': 'React',
        'vue': 'Vue.js', 
        'angular': 'Angular',
        'svelte': 'Svelte',
        'next': 'Next.js',
        'nuxt': 'Nuxt.js',
        'gatsby': 'Gatsby',
        'html': 'HTML',
        'css': 'CSS',
        'javascript': 'JavaScript',
        'typescript': 'TypeScript',
        'jquery': 'jQuery',
        'bootstrap': 'Bootstrap',
        'tailwind': 'Tailwind CSS',
        'sass': 'Sass',
        'less': 'Less',
        'webpack': 'Webpack',
        'vite': 'Vite',
        'parcel': 'Parcel'
    }
    
    backend_keywords = {
        'node': 'Node.js',
        'express': 'Express.js',
        'django': 'Django',
        'flask': 'Flask',
        'fastapi': 'FastAPI',
        'spring': 'Spring',
        'laravel': 'Laravel',
        'rails': 'Ruby on Rails',
        'asp.net': 'ASP.NET',
        'gin': 'Gin',
        'echo': 'Echo',
        'koa': 'Koa.js',
        'nestjs': 'NestJS',
        'mongodb': 'MongoDB',
        'postgresql': 'PostgreSQL',
        'mysql': 'MySQL',
        'redis': 'Redis',
        'docker': 'Docker',
        'kubernetes': 'Kubernetes',
        'nginx': 'Nginx',
        'apache': 'Apache'
    }
    
    ml_keywords = {
        'tensorflow': 'TensorFlow',
        'pytorch': 'PyTorch',
        'scikit-learn': 'Scikit-learn',
        'sklearn': 'Scikit-learn',
        'pandas': 'Pandas',
        'numpy': 'NumPy',
        'keras': 'Keras',
        'opencv': 'OpenCV',
        'matplotlib': 'Matplotlib',
        'seaborn': 'Seaborn',
        'jupyter': 'Jupyter',
        'anaconda': 'Anaconda',
        'deepfake': 'Deep Learning',
        'detection': 'Computer Vision',
        'ai': 'Artificial Intelligence',
        'machine': 'Machine Learning',
        'neural': 'Neural Networks'
    }
    
    for repo in repositories:
        # Get repository information
        name = (repo.get('name', '') or '').lower()
        description = (repo.get('description', '') or '').lower()
        language = (repo.get('language', '') or '').lower()
        topics = repo.get('topics', [])
        
        # Combine all text for analysis
        all_text = f"{name} {description} {language}"
        if topics:
            all_text += " " + " ".join(str(topic).lower() for topic in topics)
        
        # Check for frontend technologies
        for keyword, tech_name in frontend_keywords.items():
            if keyword in all_text:
                frontend_techs.add(tech_name)
        
        # Check for backend technologies
        for keyword, tech_name in backend_keywords.items():
            if keyword in all_text:
                backend_techs.add(tech_name)
        
        # Check for ML technologies
        for keyword, tech_name in ml_keywords.items():
            if keyword in all_text:
                ml_techs.add(tech_name)
        
        # Language-based tech stack inference
        if language:
            if language in ['javascript', 'typescript']:
                if 'react' in all_text or 'component' in all_text:
                    frontend_techs.add('React')
                if 'node' in all_text or 'server' in all_text:
                    backend_techs.add('Node.js')
            elif language == 'python':
                if any(keyword in all_text for keyword in ['django', 'flask', 'fastapi']):
                    backend_techs.add('Python Backend')
                if any(keyword in all_text for keyword in ['ml', 'ai', 'data', 'analysis']):
                    ml_techs.add('Python ML')
            elif language == 'java':
                backend_techs.add('Java')
                if 'spring' in all_text:
                    backend_techs.add('Spring')
    
    return {
        'frontend': [{'name': tech, 'color': get_tech_color(tech)} for tech in sorted(frontend_techs)],
        'backend': [{'name': tech, 'color': get_tech_color(tech)} for tech in sorted(backend_techs)],
        'ml': [{'name': tech, 'color': get_tech_color(tech)} for tech in sorted(ml_techs)]
    }

def extract_detailed_tech_stack(repositories: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Extract detailed tech stack with usage statistics
    """
    tech_usage = {}
    
    for repo in repositories:
        languages = repo.get('languages', {})
        for lang, bytes_count in languages.items():
            if lang not in tech_usage:
                tech_usage[lang] = {
                    'name': lang,
                    'repositories': 0,
                    'total_bytes': 0,
                    'color': get_language_color(lang)
                }
            tech_usage[lang]['repositories'] += 1
            tech_usage[lang]['total_bytes'] += bytes_count
    
    # Sort by total bytes
    sorted_techs = sorted(tech_usage.values(), key=lambda x: x['total_bytes'], reverse=True)
    
    return {
        'technologies': sorted_techs,
        'summary': {
            'total_technologies': len(sorted_techs),
            'total_repositories': len(repositories)
        }
    }

def get_tech_color(tech: str) -> str:
    """
    Get color for technology
    """
    colors = {
        'React': '#61DAFB',
        'Vue': '#4FC08D',
        'Angular': '#DD0031',
        'Node': '#339933',
        'Express': '#000000',
        'Django': '#092E20',
        'Flask': '#000000',
        'Tensorflow': '#FF6F00',
        'Pytorch': '#EE4C2C',
        'Pandas': '#150458',
        'Numpy': '#013243'
    }
    return colors.get(tech, '#6B7280')