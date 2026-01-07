"""
V3 File Detection Utilities
Advanced file type detection and analysis utilities for V3 system
"""

import os
import mimetypes
from typing import Dict, List, Set, Optional

class V3FileDetector:
    """Advanced file detection and categorization for V3 system"""
    
    def __init__(self):
        self.programming_extensions = {
            # Web Technologies
            '.html', '.htm', '.css', '.scss', '.sass', '.less',
            '.js', '.jsx', '.ts', '.tsx', '.vue', '.svelte',
            
            # Backend Languages
            '.py', '.java', '.cpp', '.c', '.cs', '.php', '.rb',
            '.go', '.rs', '.kt', '.swift', '.scala', '.clj',
            
            # Mobile Development
            '.dart', '.m', '.mm', '.h', '.hpp', '.hxx',
            
            # Functional Languages
            '.hs', '.elm', '.ml', '.fs', '.ex', '.exs',
            
            # Scripting
            '.sh', '.bash', '.zsh', '.fish', '.ps1', '.bat',
            '.pl', '.lua', '.r', '.R',
            
            # Data & Config
            '.json', '.xml', '.yaml', '.yml', '.toml', '.ini',
            '.sql', '.graphql', '.proto',
            
            # Specialized
            '.dockerfile', '.makefile', '.cmake', '.gradle',
            '.maven', '.sbt', '.cabal'
        }
        
        self.language_mapping = {
            # Web Frontend
            '.html': 'HTML', '.htm': 'HTML', '.css': 'CSS',
            '.scss': 'SCSS', '.sass': 'Sass', '.less': 'Less',
            '.js': 'JavaScript', '.jsx': 'JavaScript', 
            '.ts': 'TypeScript', '.tsx': 'TypeScript',
            '.vue': 'Vue', '.svelte': 'Svelte',
            
            # Backend Languages
            '.py': 'Python', '.java': 'Java', '.cpp': 'C++', 
            '.c': 'C', '.cs': 'C#', '.php': 'PHP', '.rb': 'Ruby',
            '.go': 'Go', '.rs': 'Rust', '.kt': 'Kotlin', 
            '.swift': 'Swift', '.scala': 'Scala',
            
            # Mobile
            '.dart': 'Dart', '.m': 'Objective-C', '.mm': 'Objective-C++',
            
            # System Languages
            '.h': 'C Header', '.hpp': 'C++ Header', '.hxx': 'C++ Header',
            
            # Scripting
            '.sh': 'Shell', '.bash': 'Bash', '.ps1': 'PowerShell',
            '.bat': 'Batch', '.pl': 'Perl', '.lua': 'Lua',
            '.r': 'R', '.R': 'R',
            
            # Data Formats
            '.json': 'JSON', '.xml': 'XML', '.yaml': 'YAML',
            '.yml': 'YAML', '.toml': 'TOML', '.sql': 'SQL',
            
            # Build & Config
            '.dockerfile': 'Dockerfile', '.makefile': 'Makefile',
            '.cmake': 'CMake', '.gradle': 'Gradle'
        }
        
        self.complexity_weights = {
            'Python': 1.0, 'JavaScript': 0.9, 'TypeScript': 0.9,
            'Java': 1.1, 'C++': 1.2, 'C': 1.2, 'C#': 1.0,
            'Go': 0.8, 'Rust': 1.1, 'PHP': 0.9, 'Ruby': 0.9,
            'HTML': 0.3, 'CSS': 0.4, 'JSON': 0.2, 'XML': 0.3,
            'Shell': 0.7, 'Dockerfile': 0.6, 'SQL': 0.8
        }
    
    def detect_file_language(self, filename: str) -> str:
        """Detect programming language from filename"""
        _, ext = os.path.splitext(filename.lower())
        return self.language_mapping.get(ext, 'Unknown')
    
    def is_analyzable_file(self, filename: str) -> bool:
        """Check if file is analyzable by V3 system"""
        _, ext = os.path.splitext(filename.lower())
        return ext in self.programming_extensions
    
    def get_file_category(self, filename: str) -> str:
        """Categorize file by type"""
        language = self.detect_file_language(filename)
        
        web_frontend = {'HTML', 'CSS', 'SCSS', 'Sass', 'Less', 'JavaScript', 'TypeScript', 'Vue', 'Svelte'}
        backend_languages = {'Python', 'Java', 'C++', 'C', 'C#', 'PHP', 'Ruby', 'Go', 'Rust', 'Kotlin', 'Swift', 'Scala'}
        mobile_languages = {'Dart', 'Objective-C', 'Objective-C++', 'Swift', 'Kotlin', 'Java'}
        scripting_languages = {'Shell', 'Bash', 'PowerShell', 'Batch', 'Perl', 'Lua', 'R'}
        data_formats = {'JSON', 'XML', 'YAML', 'TOML', 'SQL'}
        build_config = {'Dockerfile', 'Makefile', 'CMake', 'Gradle'}
        
        if language in web_frontend:
            return 'Web Frontend'
        elif language in backend_languages:
            return 'Backend'
        elif language in mobile_languages:
            return 'Mobile'
        elif language in scripting_languages:
            return 'Scripting'
        elif language in data_formats:
            return 'Data/Config'
        elif language in build_config:
            return 'Build/Config'
        else:
            return 'Other'
    
    def get_complexity_weight(self, filename: str) -> float:
        """Get complexity weight for file type"""
        language = self.detect_file_language(filename)
        return self.complexity_weights.get(language, 0.5)
    
    def analyze_file_distribution(self, filenames: List[str]) -> Dict[str, any]:
        """Analyze distribution of file types in a repository"""
        if not filenames:
            return {'total_files': 0, 'languages': {}, 'categories': {}}
        
        languages = {}
        categories = {}
        
        for filename in filenames:
            language = self.detect_file_language(filename)
            category = self.get_file_category(filename)
            
            languages[language] = languages.get(language, 0) + 1
            categories[category] = categories.get(category, 0) + 1
        
        # Calculate percentages
        total_files = len(filenames)
        language_percentages = {lang: (count / total_files) * 100 for lang, count in languages.items()}
        category_percentages = {cat: (count / total_files) * 100 for cat, count in categories.items()}
        
        # Determine primary language
        primary_language = max(languages.items(), key=lambda x: x[1])[0] if languages else 'Unknown'
        
        return {
            'total_files': total_files,
            'primary_language': primary_language,
            'languages': languages,
            'language_percentages': language_percentages,
            'categories': categories,
            'category_percentages': category_percentages,
            'analyzable_files': sum(1 for f in filenames if self.is_analyzable_file(f))
        }
    
    def get_search_directories(self) -> List[str]:
        """Get list of directories to search for files"""
        return [
            'root', 'src', 'lib', 'app', 'main', 'scripts',
            'backend', 'server', 'api', 'services',
            'frontend', 'client', 'web', 'public',
            'components', 'pages', 'views', 'templates',
            'utils', 'helpers', 'common', 'shared',
            'config', 'settings', 'env',
            'tests', 'test', '__tests__', 'spec',
            'docs', 'documentation',
            'assets', 'static', 'resources'
        ]
    
    def should_analyze_directory(self, directory_name: str) -> bool:
        """Check if directory should be analyzed"""
        skip_directories = {
            'node_modules', '.git', '.svn', '.hg',
            '__pycache__', '.pytest_cache', '.mypy_cache',
            'venv', 'env', '.env', 'virtualenv',
            'build', 'dist', 'target', 'bin', 'obj',
            '.idea', '.vscode', '.vs',
            'coverage', '.coverage', '.nyc_output',
            'logs', 'log', 'tmp', 'temp', '.tmp'
        }
        
        return directory_name.lower() not in skip_directories