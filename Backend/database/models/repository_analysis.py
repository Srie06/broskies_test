"""
Repository Analysis Model - Individual repository analysis results
Stores detailed analysis data for each repository evaluated during user scans
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class RepositoryAnalysis(Base):
    """
    Individual repository analysis results
    Stores comprehensive analysis data for each repository
    """
    __tablename__ = "repository_analyses"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Repository identification
    repository_name = Column(String(255), nullable=False, index=True)  # e.g., "raseen2305/Movie-Finder"
    repository_owner = Column(String(100), nullable=False, index=True)  # e.g., "raseen2305"
    repository_slug = Column(String(155), nullable=False, index=True)   # e.g., "Movie-Finder"
    
    # User association
    github_username = Column(String(100), nullable=False, index=True)
    
    # Repository metadata
    primary_language = Column(String(50))
    stars = Column(Integer, default=0)
    forks = Column(Integer, default=0)
    repository_size = Column(Integer, default=0)  # in KB
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
    
    # Analysis scores
    overall_score = Column(Float, nullable=False, index=True)
    quality_score = Column(Float, nullable=False)
    activity_score = Column(Float, nullable=False)
    authenticity_score = Column(Float, nullable=False)
    
    # File analysis details
    files_discovered = Column(Integer, default=0)
    files_analyzed = Column(Integer, default=0)
    total_functions = Column(Integer, default=0)
    complexity_score = Column(Float, default=0.0)
    average_complexity = Column(Float, default=0.0)
    
    # Authenticity analysis
    bot_score = Column(Float, default=0.0)
    regularity_score = Column(Float, default=0.0)
    authenticity_pattern = Column(String(50))  # "Human-like", "Bot-like", etc.
    
    # Analysis metadata
    analysis_phase = Column(String(50))  # "Standard", "Deep Scan", etc.
    analysis_success = Column(Boolean, default=True)
    processing_time_seconds = Column(Float, default=0.0)
    
    # Detailed analysis data (JSONB for flexibility)
    file_analysis_details = Column(JSONB)  # Individual file analysis results
    commit_analysis = Column(JSONB)        # Commit pattern analysis
    v3_analysis_data = Column(JSONB)       # Complete V3 analysis results
    
    # Timestamps
    analyzed_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    scan_session_id = Column(String(100))  # Link to the scan session
    
    # Indexes for efficient querying
    __table_args__ = (
        {'postgresql_partition_by': 'RANGE (analyzed_at)'},  # Partition by date for performance
    )
    
    def __repr__(self):
        return f"<RepositoryAnalysis(repository='{self.repository_name}', score={self.overall_score}, user='{self.github_username}')>"
    
    def to_dict(self, include_detailed_data=False):
        """Convert to dictionary for API responses"""
        base_data = {
            'id': self.id,
            'repository_name': self.repository_name,
            'repository_owner': self.repository_owner,
            'repository_slug': self.repository_slug,
            'github_username': self.github_username,
            'primary_language': self.primary_language,
            'stars': self.stars,
            'forks': self.forks,
            'repository_size': self.repository_size,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'overall_score': self.overall_score,
            'quality_score': self.quality_score,
            'activity_score': self.activity_score,
            'authenticity_score': self.authenticity_score,
            'files_discovered': self.files_discovered,
            'files_analyzed': self.files_analyzed,
            'total_functions': self.total_functions,
            'complexity_score': self.complexity_score,
            'average_complexity': self.average_complexity,
            'bot_score': self.bot_score,
            'regularity_score': self.regularity_score,
            'authenticity_pattern': self.authenticity_pattern,
            'analysis_phase': self.analysis_phase,
            'analysis_success': self.analysis_success,
            'processing_time_seconds': self.processing_time_seconds,
            'analyzed_at': self.analyzed_at.isoformat() if self.analyzed_at else None,
            'scan_session_id': self.scan_session_id
        }
        
        if include_detailed_data:
            base_data.update({
                'file_analysis_details': self.file_analysis_details,
                'commit_analysis': self.commit_analysis,
                'v3_analysis_data': self.v3_analysis_data
            })
        
        return base_data