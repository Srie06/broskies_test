"""
Configuration file for the GitHub Repository Scoring System
All weights, thresholds, and parameters are defined here for easy tuning
"""

from dataclasses import dataclass
from typing import Dict

@dataclass
class ScoringConfig:
    """Configuration class for all scoring parameters"""
    
    # =============================================================================
    # QUALITY METRICS WEIGHTS
    # =============================================================================
    QUALITY_WEIGHTS: Dict[str, float] = None
    
    # Structure scoring parameters
    STRUCTURE_ESSENTIAL_FILES: Dict[str, int] = None
    STRUCTURE_CI_BONUS: int = 15
    STRUCTURE_DOCS_BONUS: int = 10
    STRUCTURE_PACKAGE_BONUS: int = 10
    
    # Code quality parameters
    CODE_QUALITY_BASE_SCORE: float = 70.0
    CODE_QUALITY_LANGUAGE_DIVERSITY_BONUS: Dict[str, int] = None
    CODE_QUALITY_SIZE_OPTIMAL_RANGE: tuple = (100, 50000)  # KB
    CODE_QUALITY_SIZE_LARGE_PENALTY: int = 5
    CODE_QUALITY_STRUCTURE_BONUS: int = 10
    
    # Testing parameters
    TESTS_DIR_BONUS: int = 40
    TESTS_FILES_BONUS: int = 20
    TESTS_FRAMEWORK_BONUS: int = 20
    TESTS_CI_BONUS: int = 20
    
    # Security parameters
    SECURITY_BASE_SCORE: float = 60.0
    SECURITY_GITIGNORE_BONUS: int = 20
    SECURITY_POLICY_BONUS: int = 15
    SECURITY_DEPS_BONUS: int = 10
    SECURITY_SECRETS_PENALTY: int = 15
    
    # =============================================================================
    # ACTIVITY METRICS WEIGHTS
    # =============================================================================
    ACTIVITY_WEIGHTS: Dict[str, float] = None
    
    # Activity continuity parameters
    ACTIVITY_RECENT_BONUS: int = 30
    ACTIVITY_CONSISTENCY_BONUS: int = 20
    ACTIVITY_SPAN_YEAR_BONUS: int = 25
    ACTIVITY_SPAN_QUARTER_BONUS: int = 15
    ACTIVITY_FREQUENCY_HIGH_BONUS: int = 15
    ACTIVITY_FREQUENCY_MED_BONUS: int = 10
    ACTIVITY_DUMP_AVOIDANCE_BONUS: int = 10
    
    # Commit style parameters
    COMMIT_STYLE_BASE_SCORE: float = 50.0
    COMMIT_STYLE_LENGTH_OPTIMAL: tuple = (20, 72)
    COMMIT_STYLE_LENGTH_BONUS: int = 20
    COMMIT_STYLE_LENGTH_SHORT_PENALTY: int = 15
    COMMIT_STYLE_UNIQUENESS_BONUS: int = 15
    COMMIT_STYLE_UNIQUENESS_PENALTY: int = 20
    COMMIT_STYLE_CONVENTIONAL_BONUS: int = 15
    
    # Collaboration parameters
    COLLABORATION_CONTRIBUTOR_SCORES: Dict[str, int] = None
    COLLABORATION_ISSUES_MULTIPLIER: int = 2
    COLLABORATION_ISSUES_MAX: int = 20
    COLLABORATION_PRS_MULTIPLIER: int = 3
    COLLABORATION_PRS_MAX: int = 25
    COLLABORATION_STARS_DIVISOR: int = 10
    COLLABORATION_STARS_MAX: int = 15
    COLLABORATION_FORKS_DIVISOR: int = 5
    COLLABORATION_FORKS_MAX: int = 10
    
    # Maintenance parameters
    MAINTENANCE_BASE_SCORE: float = 50.0
    MAINTENANCE_UPDATE_BONUSES: Dict[str, int] = None
    MAINTENANCE_UPDATE_PENALTY: int = 10
    MAINTENANCE_RELEASES_MULTIPLIER: int = 5
    MAINTENANCE_RELEASES_MAX: int = 20
    MAINTENANCE_SEMANTIC_BONUS: int = 10
    MAINTENANCE_ISSUE_CLOSE_BONUSES: Dict[str, int] = None
    
    # =============================================================================
    # AUTHENTICITY METRICS WEIGHTS
    # =============================================================================
    AUTHENTICITY_WEIGHTS: Dict[str, float] = None
    
    # AI code detection parameters
    AI_CODE_GENERIC_COMMIT_WEIGHT: float = 0.3
    AI_CODE_STRUCTURE_WEIGHT: float = 0.2
    AI_CODE_README_WEIGHT: float = 0.3
    AI_CODE_TIMING_WEIGHT: float = 0.2
    AI_CODE_TIMING_THRESHOLD: int = 3600  # seconds
    
    # AI text detection parameters
    AI_TEXT_LENGTH_THRESHOLD: int = 500
    AI_TEXT_LENGTH_WEIGHT: float = 0.2
    AI_TEXT_BUZZWORD_WEIGHT: float = 0.3
    AI_TEXT_STRUCTURE_WEIGHT: float = 0.1
    AI_TEXT_FORMAL_WEIGHT: float = 0.2
    
    # Bot activity detection parameters
    BOT_TIMING_STRICT_THRESHOLD: int = 60  # seconds
    BOT_TIMING_LOOSE_THRESHOLD: int = 300  # seconds
    BOT_TIMING_STRICT_SCORE: float = 0.4
    BOT_TIMING_LOOSE_SCORE: float = 0.2
    BOT_MESSAGE_UNIQUENESS_WEIGHT: float = 0.3
    BOT_PATTERN_WEIGHT: float = 0.3
    
    # Fake engagement detection parameters
    FAKE_STAR_FORK_RATIO_HIGH: int = 50
    FAKE_STAR_FORK_RATIO_MED: int = 20
    FAKE_STAR_WATCHER_RATIO_THRESHOLD: int = 10
    FAKE_STARS_PER_DAY_HIGH: int = 10
    FAKE_STARS_PER_DAY_MED: int = 5
    FAKE_ROUND_NUMBER_BONUS: int = 10
    
    # =============================================================================
    # OVERALL SCORING WEIGHTS
    # =============================================================================
    OVERALL_WEIGHTS: Dict[str, float] = None
    
    # Score thresholds for explanations
    SCORE_EXCELLENT_THRESHOLD: float = 80.0
    SCORE_GOOD_THRESHOLD: float = 60.0
    SCORE_FAIR_THRESHOLD: float = 40.0
    
    # Individual metric thresholds
    METRIC_HIGH_THRESHOLD: float = 80.0
    METRIC_GOOD_THRESHOLD: float = 70.0
    METRIC_FAIR_THRESHOLD: float = 50.0
    METRIC_POOR_THRESHOLD: float = 30.0
    
    # AI detection thresholds
    AI_HIGH_RISK_THRESHOLD: float = 0.7
    AI_MEDIUM_RISK_THRESHOLD: float = 0.5
    
    def __post_init__(self):
        """Initialize default values after dataclass creation"""
        if self.QUALITY_WEIGHTS is None:
            self.QUALITY_WEIGHTS = {
                'structure': 0.25,
                'code_quality': 0.30,
                'tests': 0.25,
                'security': 0.20
            }
        
        if self.STRUCTURE_ESSENTIAL_FILES is None:
            self.STRUCTURE_ESSENTIAL_FILES = {
                'readme.md': 20,
                'readme.txt': 15,
                'readme': 10,
                'license': 15,
                'license.md': 15,
                'license.txt': 15,
                '.gitignore': 10,
                'contributing.md': 8,
                'code_of_conduct.md': 5,
                'security.md': 5,
                'changelog.md': 5,
                'changelog': 3
            }
        
        if self.CODE_QUALITY_LANGUAGE_DIVERSITY_BONUS is None:
            self.CODE_QUALITY_LANGUAGE_DIVERSITY_BONUS = {
                1: 5,      # Focused project
                2: 10,     # Good diversity (2-4 languages)
                3: 10,
                4: 10,
                'excess': -5  # Too many languages (>4)
            }
        
        if self.ACTIVITY_WEIGHTS is None:
            self.ACTIVITY_WEIGHTS = {
                'continuity': 0.30,
                'commit_style': 0.25,
                'collaboration': 0.25,
                'maintenance': 0.20
            }
        
        if self.COLLABORATION_CONTRIBUTOR_SCORES is None:
            self.COLLABORATION_CONTRIBUTOR_SCORES = {
                1: 20,      # Solo project
                '2-5': 40,  # Small team
                '6-20': 50, # Medium team
                'large': 45 # Large team
            }
        
        if self.MAINTENANCE_UPDATE_BONUSES is None:
            self.MAINTENANCE_UPDATE_BONUSES = {
                30: 25,   # Updated within 30 days
                90: 15,   # Updated within 90 days
                365: 5    # Updated within 1 year
            }
        
        if self.MAINTENANCE_ISSUE_CLOSE_BONUSES is None:
            self.MAINTENANCE_ISSUE_CLOSE_BONUSES = {
                0.8: 15,  # 80% close rate
                0.6: 10   # 60% close rate
            }
        
        if self.AUTHENTICITY_WEIGHTS is None:
            self.AUTHENTICITY_WEIGHTS = {
                'ai_code': 0.25,
                'ai_text': 0.25,
                'doc_consistency': 0.20,
                'bot_activity': 0.15,
                'fake_engagement': 0.15
            }
        
        if self.OVERALL_WEIGHTS is None:
            self.OVERALL_WEIGHTS = {
                'quality': 0.40,
                'activity': 0.35,
                'authenticity': 0.25
            }

# Create default configuration instance
DEFAULT_CONFIG = ScoringConfig()

# AI detection patterns and keywords
AI_DETECTION_PATTERNS = {
    'generic_commit_patterns': [
        r'^(initial commit|first commit|add .+|update .+|fix .+)$',
        r'^(added|updated|fixed|removed) .+$',
        r'^.{1,10}$'  # Very short messages
    ],
    
    'bot_commit_patterns': [
        r'^automated commit',
        r'^auto-update',
        r'^bot:',
        r'^\[bot\]',
        r'^update \d+$',
        r'^commit \d+$'
    ],
    
    'conventional_commit_patterns': [
        r'^(feat|fix|docs|style|refactor|test|chore)(\(.+\))?: .+',
        r'^(add|update|remove|fix|improve): .+',
        r'^[A-Z][a-z]+ .+'  # Capitalized first word
    ],
    
    'ai_readme_phrases': [
        'this project is a powerful',
        'comprehensive solution',
        'cutting-edge technology',
        'state-of-the-art',
        'robust and scalable',
        'user-friendly interface',
        'seamless integration',
        'innovative approach',
        'advanced features',
        'high-performance',
        'enterprise-grade',
        'world-class'
    ],
    
    'ai_formal_patterns': [
        r'this project (aims to|seeks to|is designed to)',
        r'our (solution|approach|methodology)',
        r'(furthermore|moreover|additionally|consequently)',
        r'(utilize|leverage|implement|facilitate)'
    ]
}

# Technology detection mappings
TECHNOLOGY_MAPPINGS = {
    'python': ['python', 'py', 'django', 'flask', 'fastapi', 'pandas', 'numpy'],
    'javascript': ['javascript', 'js', 'node', 'react', 'vue', 'angular', 'express'],
    'java': ['java', 'spring', 'maven', 'gradle', 'hibernate'],
    'go': ['go', 'golang', 'gin', 'echo'],
    'rust': ['rust', 'cargo', 'actix', 'tokio'],
    'typescript': ['typescript', 'ts', 'nest', 'angular'],
    'c++': ['c++', 'cpp', 'cmake', 'boost'],
    'c#': ['c#', 'csharp', '.net', 'asp.net', 'entity'],
    'php': ['php', 'laravel', 'symfony', 'composer'],
    'ruby': ['ruby', 'rails', 'gem', 'bundler'],
    'swift': ['swift', 'ios', 'xcode', 'cocoapods'],
    'kotlin': ['kotlin', 'android', 'gradle'],
    'dart': ['dart', 'flutter'],
    'scala': ['scala', 'sbt', 'akka'],
    'r': ['r', 'rstudio', 'cran'],
    'matlab': ['matlab', 'simulink'],
    'shell': ['bash', 'shell', 'zsh', 'fish']
}

# File patterns for different categories
FILE_PATTERNS = {
    'test_directories': ['test', 'tests', '__tests__', 'spec', 'specs', 'testing'],
    'test_files': ['test_', '_test.', '.test.', '.spec.', '_spec.'],
    'test_frameworks': [
        'jest.config', 'pytest.ini', 'phpunit.xml', 'testng.xml',
        'karma.conf', 'mocha.opts', '.rspec', 'vitest.config'
    ],
    'ci_indicators': ['.github', '.gitlab-ci.yml', '.travis.yml', 'jenkinsfile', '.circleci'],
    'package_files': [
        'package.json', 'requirements.txt', 'pom.xml', 'cargo.toml', 
        'go.mod', 'composer.json', 'gemfile', 'setup.py', 'pyproject.toml'
    ],
    'security_files': ['security.md', 'security.txt', '.security'],
    'dependency_locks': [
        'package-lock.json', 'yarn.lock', 'pipfile.lock', 'composer.lock',
        'cargo.lock', 'go.sum', 'gemfile.lock'
    ],
    'suspicious_files': ['config.json', 'secrets.json', '.env', 'credentials', 'keys.json'],
    'good_structure_dirs': ['src', 'lib', 'app', 'components', 'utils', 'models', 'services'],
    'docs_dirs': ['doc', 'docs', 'documentation', 'wiki']
}

# Export configuration for easy import
__all__ = ['DEFAULT_CONFIG', 'ScoringConfig', 'AI_DETECTION_PATTERNS', 'TECHNOLOGY_MAPPINGS', 'FILE_PATTERNS']