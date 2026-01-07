"""
Database models for V3 BroskiesHub with enhanced security
PostgreSQL with JSONB for flexible V3 scan data storage
"""

from sqlalchemy import Column, String, Float, DateTime, Text, Integer, Boolean, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.sql import func
from datetime import datetime, timedelta
import uuid
from cryptography.fernet import Fernet
import os
import json

Base = declarative_base()

# Encryption key for sensitive data
ENCRYPTION_KEY = os.getenv('ENCRYPTION_KEY', Fernet.generate_key())
cipher_suite = Fernet(ENCRYPTION_KEY)

class V3ScanResult(Base):
    """V3 Complete Analysis scan results with enhanced security"""
    __tablename__ = "v3_scan_results"
    
    # Primary identifiers
    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(String(50), unique=True, index=True, nullable=False)
    username = Column(String(100), index=True, nullable=False)
    
    # Scan metadata
    repository_count = Column(Integer, default=0)
    successful_analyses = Column(Integer, default=0)
    success_rate = Column(Float, default=0.0)
    processing_time_minutes = Column(Float, default=0.0)
    total_files_analyzed = Column(Integer, default=0)
    
    # V3 Scores
    overall_score = Column(Float, index=True)
    quality_score = Column(Float)
    activity_score = Column(Float)
    authenticity_score = Column(Float)
    
    # Complete V3 scan data (JSONB for flexibility)
    scan_data = Column(JSONB, nullable=False)
    
    # Discovery insights
    discovery_insights = Column(JSONB)
    detailed_analysis = Column(JSONB)
    
    # Security and audit
    user_ip = Column(String(45))  # IPv6 support
    user_agent = Column(Text)
    github_token_hash = Column(String(64))  # SHA-256 hash for tracking
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    expires_at = Column(DateTime(timezone=True), index=True)  # Data retention
    
    # Status tracking
    status = Column(String(20), default='completed', index=True)  # completed, failed, expired
    is_public = Column(Boolean, default=False)  # For public showcase
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.scan_id:
            self.scan_id = str(uuid.uuid4())
        if not self.expires_at:
            self.expires_at = datetime.utcnow() + timedelta(days=30)  # 30-day retention
    
    def to_dict(self, include_sensitive=False):
        """Convert to dictionary with optional sensitive data exclusion"""
        data = {
            'id': self.id,
            'scan_id': self.scan_id,
            'username': self.username,
            'repository_count': self.repository_count,
            'successful_analyses': self.successful_analyses,
            'success_rate': self.success_rate,
            'processing_time_minutes': self.processing_time_minutes,
            'total_files_analyzed': self.total_files_analyzed,
            'overall_score': self.overall_score,
            'quality_score': self.quality_score,
            'activity_score': self.activity_score,
            'authenticity_score': self.authenticity_score,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'status': self.status,
            'is_public': self.is_public
        }
        
        if include_sensitive:
            data.update({
                'scan_data': self.scan_data,
                'discovery_insights': self.discovery_insights,
                'detailed_analysis': self.detailed_analysis
            })
        
        return data

class UserSession(Base):
    """Secure user session management"""
    __tablename__ = "user_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(50), unique=True, index=True, nullable=False)
    user_id = Column(String(100), index=True)  # GitHub user ID
    username = Column(String(100), index=True)  # GitHub username
    
    # Encrypted sensitive data
    github_token_encrypted = Column(Text)  # Encrypted GitHub token
    user_data_encrypted = Column(Text)     # Encrypted user profile data
    
    # Session metadata
    ip_address = Column(String(45))
    user_agent = Column(Text)
    last_activity = Column(DateTime(timezone=True), default=func.now())
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), index=True)
    
    # Status
    is_active = Column(Boolean, default=True, index=True)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.session_id:
            self.session_id = str(uuid.uuid4())
        if not self.expires_at:
            self.expires_at = datetime.utcnow() + timedelta(hours=24)  # 24-hour sessions
    
    def encrypt_github_token(self, token: str):
        """Encrypt and store GitHub token"""
        if token:
            self.github_token_encrypted = cipher_suite.encrypt(token.encode()).decode()
    
    def decrypt_github_token(self) -> str:
        """Decrypt GitHub token"""
        if self.github_token_encrypted:
            return cipher_suite.decrypt(self.github_token_encrypted.encode()).decode()
        return None
    
    def encrypt_user_data(self, user_data: dict):
        """Encrypt and store user data"""
        if user_data:
            json_data = json.dumps(user_data)
            self.user_data_encrypted = cipher_suite.encrypt(json_data.encode()).decode()
    
    def decrypt_user_data(self) -> dict:
        """Decrypt user data"""
        if self.user_data_encrypted:
            decrypted = cipher_suite.decrypt(self.user_data_encrypted.encode()).decode()
            return json.loads(decrypted)
        return {}

class ScanQueue(Base):
    """Queue management for distributed scanning"""
    __tablename__ = "scan_queue"
    
    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(String(50), unique=True, index=True, nullable=False)
    task_id = Column(String(50), index=True)  # Celery task ID
    
    # Scan parameters
    scan_type = Column(String(20), index=True)  # 'user', 'repository', 'batch'
    target = Column(String(200), nullable=False)  # Username or repo URL
    priority = Column(Integer, default=0, index=True)  # Higher = more priority
    
    # Queue status
    status = Column(String(20), default='queued', index=True)  # queued, processing, completed, failed
    progress = Column(Integer, default=0)  # 0-100
    
    # User context
    user_session_id = Column(String(50), index=True)
    user_ip = Column(String(45))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    
    # Results
    result_scan_id = Column(String(50))  # Links to V3ScanResult
    error_message = Column(Text)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.scan_id:
            self.scan_id = str(uuid.uuid4())

class AuditLog(Base):
    """Comprehensive audit logging for security"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # User context
    user_id = Column(String(100), index=True)
    username = Column(String(100), index=True)
    session_id = Column(String(50), index=True)
    
    # Action details
    action = Column(String(50), index=True, nullable=False)  # scan_user, view_dashboard, download_report
    resource = Column(String(200))  # Target of the action
    resource_type = Column(String(50), index=True)  # user, repository, dashboard
    
    # Request context
    ip_address = Column(String(45), index=True)
    user_agent = Column(Text)
    request_method = Column(String(10))
    request_path = Column(String(500))
    
    # Response details
    status_code = Column(Integer, index=True)
    response_time_ms = Column(Integer)
    
    # Additional metadata
    metadata = Column(JSONB)  # Flexible additional data
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Security flags
    is_suspicious = Column(Boolean, default=False, index=True)
    risk_score = Column(Integer, default=0, index=True)  # 0-100

class SystemMetrics(Base):
    """System performance and usage metrics"""
    __tablename__ = "system_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Metric details
    metric_name = Column(String(100), index=True, nullable=False)
    metric_value = Column(Float, nullable=False)
    metric_unit = Column(String(20))  # requests/min, ms, bytes, etc.
    
    # Context
    component = Column(String(50), index=True)  # api, scanner, database, queue
    environment = Column(String(20), index=True)  # production, staging, development
    
    # Metadata
    metadata = Column(JSONB)
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

# Create indexes for optimal performance
Index('idx_v3_scan_username_created', V3ScanResult.username, V3ScanResult.created_at.desc())
Index('idx_v3_scan_score_created', V3ScanResult.overall_score.desc(), V3ScanResult.created_at.desc())
Index('idx_user_session_active', UserSession.is_active, UserSession.expires_at)
Index('idx_scan_queue_status_priority', ScanQueue.status, ScanQueue.priority.desc())
Index('idx_audit_user_action', AuditLog.user_id, AuditLog.action, AuditLog.created_at.desc())
Index('idx_audit_suspicious', AuditLog.is_suspicious, AuditLog.risk_score.desc())
Index('idx_metrics_component_time', SystemMetrics.component, SystemMetrics.created_at.desc())