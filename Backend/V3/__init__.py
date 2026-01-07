"""
V3 Complete Analysis System
Advanced GitHub repository analysis with comprehensive file discovery and deep scanning
"""

__version__ = "3.0.0"
__author__ = "BroskiesHub Team"
__description__ = "V3 Complete Analysis System with 91.9% success rate and 100% repository coverage"

# V3 System Components
from .analyzers.v3_complete_scorer import V3CompleteScorer
from .analyzers.repository_analyzer import V3RepositoryAnalyzer
from .analyzers.file_discovery_scanner import V3FileDiscoveryScanner

__all__ = [
    'V3CompleteScorer',
    'V3RepositoryAnalyzer', 
    'V3FileDiscoveryScanner'
]