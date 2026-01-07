"""
Enhanced V2 Analyzer with comprehensive file discovery
Fixes the issue where repositories show "No analyzable files found"
"""

import asyncio
import json
import os
import ast
import re
import statistics
import hashlib
from datetime import datetime
from typing import Dict, Any, List, Tuple
import aiohttp
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class V3RepositoryAnalyzer:
    """Enhanced V2 analyzer with comprehensive file discovery"""
    
    def __init__(self, github_token: str = None):
        self.github_token = github_token
    
    def get_comprehensive_discovery_query(self) -> str:
        """GraphQL query that discovers files in ALL common directories"""
        return """
        query($owner: String!, $name: String!) {
          repository(owner: $owner, name: $name) {
            name
            description
            createdAt
            updatedAt
            pushedAt
            stargazerCount
            forkCount
            watchers { totalCount }
            primaryLanguage { name }
            
            languages(first: 10) {
              edges {
                size
                node { name }
              }
            }
            
            # Get complete root directory structure
            rootFiles: object(expression: "HEAD:") {
              ... on Tree {
                entries {
                  name
                  type
                  object {
                    ... on Blob {
                      text
                      byteSize
                    }
                  }
                }
              }
            }
            
            # Get src directory
            srcFiles: object(expression: "HEAD:src") {
              ... on Tree {
                entries {
                  name
                  type
                  object {
                    ... on Blob {
                      text
                      byteSize
                    }
                  }
                }
              }
            }
            
            # Get backend directory
            backendFiles: object(expression: "HEAD:backend") {
              ... on Tree {
                entries {
                  name
                  type
                  object {
                    ... on Blob {
                      text
                      byteSize
                    }
                  }
                }
              }
            }
            
            # Get server directory
            serverFiles: object(expression: "HEAD:server") {
              ... on Tree {
                entries {
                  name
                  type
                  object {
                    ... on Blob {
                      text
                      byteSize
                    }
                  }
                }
              }
            }
            
            # Get lib directory
            libFiles: object(expression: "HEAD:lib") {
              ... on Tree {
                entries {
                  name
                  type
                  object {
                    ... on Blob {
                      text
                      byteSize
                    }
                  }
                }
              }
            }
            
            # Get app directory
            appFiles: object(expression: "HEAD:app") {
              ... on Tree {
                entries {
                  name
                  type
                  object {
                    ... on Blob {
                      text
                      byteSize
                    }
                  }
                }
              }
            }
            
            # Get main directory
            mainFiles: object(expression: "HEAD:main") {
              ... on Tree {
                entries {
                  name
                  type
                  object {
                    ... on Blob {
                      text
                      byteSize
                    }
                  }
                }
              }
            }
            
            # Get scripts directory
            scriptsFiles: object(expression: "HEAD:scripts") {
              ... on Tree {
                entries {
                  name
                  type
                  object {
                    ... on Blob {
                      text
                      byteSize
                    }
                  }
                }
              }
            }
            
            # Get Assets directory (for Unity/Game projects)
            assetsFiles: object(expression: "HEAD:Assets") {
              ... on Tree {
                entries {
                  name
                  type
                  object {
                    ... on Blob {
                      text
                      byteSize
                    }
                  }
                }
              }
            }
            
            # Get public directory
            publicFiles: object(expression: "HEAD:public") {
              ... on Tree {
                entries {
                  name
                  type
                  object {
                    ... on Blob {
                      text
                      byteSize
                    }
                  }
                }
              }
            }
            
            # Commit history for timing analysis
            defaultBranchRef {
              target {
                ... on Commit {
                  history(first: 50) {
                    edges {
                      node {
                        message
                        committedDate
                        author {
                          name
                          user {
                            login
                            createdAt
                          }
                        }
                      }
                    }
                  }
                }
              }
            }
            
            # Stargazers for authenticity analysis
            stargazers(first: 10, orderBy: {field: STARRED_AT, direction: DESC}) {
              edges {
                node {
                  login
                  createdAt
                  followers { totalCount }
                }
                starredAt
              }
            }
          }
        }
        """
    
    async def fetch_repository_data(self, owner: str, repo: str) -> Dict[str, Any]:
        """Fetch repository data with comprehensive file discovery"""
        query = self.get_comprehensive_discovery_query()
        variables = {"owner": owner, "name": repo}
        
        headers = {
            'Content-Type': 'application/json',
            'User-Agent': 'Enhanced-V2-Repository-Validator/1.0'
        }
        
        if self.github_token:
            headers['Authorization'] = f'Bearer {self.github_token}'
        
        payload = {"query": query, "variables": variables}
        
        async with aiohttp.ClientSession(headers=headers) as session:
            async with session.post("https://api.github.com/graphql", json=payload) as response:
                if response.status == 200:
                    result = await response.json()
                    if 'errors' in result:
                        raise Exception(f"GraphQL errors: {result['errors']}")
                    return result['data']['repository']
                else:
                    error_text = await response.text()
                    raise Exception(f"GraphQL request failed: {response.status} - {error_text}")
    
    def discover_analyzable_files(self, repo_data: Dict[str, Any]) -> List[Tuple[str, str, str, int]]:
        """Discover all analyzable files in ALL directories"""
        analyzable_files = []  # (location, filename, content, size)
        
        # Check ALL possible directories
        directories_to_check = {
            'root': repo_data.get('rootFiles'),
            'src': repo_data.get('srcFiles'),
            'backend': repo_data.get('backendFiles'),
            'server': repo_data.get('serverFiles'),
            'lib': repo_data.get('libFiles'),
            'app': repo_data.get('appFiles'),
            'main': repo_data.get('mainFiles'),
            'scripts': repo_data.get('scriptsFiles'),
            'Assets': repo_data.get('assetsFiles'),  # Unity projects
            'public': repo_data.get('publicFiles')
        }
        
        for location, dir_data in directories_to_check.items():
            if dir_data and 'entries' in dir_data:
                for entry in dir_data['entries']:
                    if entry['type'] == 'blob':
                        filename = entry['name']
                        file_obj = entry.get('object', {})
                        
                        # Check if it's an analyzable file type
                        if self.is_analyzable_file(filename):
                            content = file_obj.get('text', '')
                            size = file_obj.get('byteSize', 0)
                            
                            if content and len(content.strip()) > 20:  # Lower threshold
                                analyzable_files.append((location, filename, content, size))
                                logger.info(f"Found analyzable file: {location}/{filename} ({size} bytes)")
        
        return analyzable_files
    
    def is_analyzable_file(self, filename: str) -> bool:
        """Check if a file is analyzable for complexity - EXPANDED list"""
        analyzable_extensions = [
            # Programming languages
            '.py',      # Python
            '.js',      # JavaScript
            '.ts',      # TypeScript
            '.jsx',     # React JSX
            '.tsx',     # TypeScript JSX
            '.java',    # Java
            '.cpp',     # C++
            '.c',       # C
            '.cs',      # C#
            '.php',     # PHP
            '.rb',      # Ruby
            '.go',      # Go
            '.rs',      # Rust
            '.m',       # MATLAB/Octave
            '.cc',      # C++
            '.cxx',     # C++
            '.h',       # C/C++ headers
            '.hpp',     # C++ headers
            '.swift',   # Swift
            '.kt',      # Kotlin
            '.scala',   # Scala
            '.pl',      # Perl
            '.sh',      # Shell scripts
            '.bash',    # Bash scripts
            '.ps1',     # PowerShell
            '.r',       # R
            '.R',       # R
            '.dart',    # Dart
            '.lua',     # Lua
            '.vim',     # Vim script
            '.sql',     # SQL
            '.asm',     # Assembly
            '.s',       # Assembly
            '.f',       # Fortran
            '.f90',     # Fortran 90
            '.pas',     # Pascal
            '.ada',     # Ada
            '.ml',      # OCaml
            '.hs',      # Haskell
            '.clj',     # Clojure
            '.ex',      # Elixir
            '.exs',     # Elixir
            '.erl',     # Erlang
            '.jl',      # Julia
            '.nim',     # Nim
            '.cr',      # Crystal
            '.d',       # D
            '.zig',     # Zig
        ]
        
        return any(filename.lower().endswith(ext) for ext in analyzable_extensions)
    
    def analyze_python_ast(self, content: str, filename: str) -> Dict[str, Any]:
        """Analyze Python code using AST"""
        try:
            tree = ast.parse(content)
            
            class ComplexityVisitor(ast.NodeVisitor):
                def __init__(self):
                    self.complexity = 1
                    self.functions = 0
                    self.classes = 0
                    self.branches = 0
                    self.loops = 0
                    self.imports = 0
                    self.max_depth = 0
                    self.current_depth = 0
                
                def visit_FunctionDef(self, node):
                    self.functions += 1
                    self.complexity += 1
                    self.current_depth += 1
                    self.max_depth = max(self.max_depth, self.current_depth)
                    self.generic_visit(node)
                    self.current_depth -= 1
                
                def visit_AsyncFunctionDef(self, node):
                    self.functions += 1
                    self.complexity += 1
                    self.current_depth += 1
                    self.max_depth = max(self.max_depth, self.current_depth)
                    self.generic_visit(node)
                    self.current_depth -= 1
                
                def visit_ClassDef(self, node):
                    self.classes += 1
                    self.current_depth += 1
                    self.max_depth = max(self.max_depth, self.current_depth)
                    self.generic_visit(node)
                    self.current_depth -= 1
                
                def visit_If(self, node):
                    self.complexity += 1
                    self.branches += 1
                    self.generic_visit(node)
                
                def visit_While(self, node):
                    self.complexity += 1
                    self.loops += 1
                    self.generic_visit(node)
                
                def visit_For(self, node):
                    self.complexity += 1
                    self.loops += 1
                    self.generic_visit(node)
                
                def visit_Try(self, node):
                    self.complexity += 1
                    self.generic_visit(node)
                
                def visit_Import(self, node):
                    self.imports += 1
                    self.generic_visit(node)
                
                def visit_ImportFrom(self, node):
                    self.imports += 1
                    self.generic_visit(node)
            
            visitor = ComplexityVisitor()
            visitor.visit(tree)
            
            lines = content.split('\n')
            total_lines = len([line for line in lines if line.strip()])
            comment_lines = len([line for line in lines if line.strip().startswith('#')])
            
            # Calculate repetitive patterns
            line_hashes = [hashlib.md5(line.strip().encode()).hexdigest() 
                          for line in lines if line.strip()]
            unique_lines = len(set(line_hashes))
            repetitive_ratio = 1 - (unique_lines / len(line_hashes)) if line_hashes else 0
            
            return {
                'success': True,
                'filename': filename,
                'language': 'python',
                'cyclomatic_complexity': visitor.complexity,
                'function_count': visitor.functions,
                'class_count': visitor.classes,
                'branching_factor': visitor.branches,
                'loop_count': visitor.loops,
                'import_count': visitor.imports,
                'max_depth': visitor.max_depth,
                'total_lines': total_lines,
                'comment_lines': comment_lines,
                'repetitive_patterns': repetitive_ratio,
                'complexity_per_function': visitor.complexity / max(visitor.functions, 1),
                'code_to_comment_ratio': (total_lines - comment_lines) / max(total_lines, 1)
            }
            
        except SyntaxError as e:
            logger.warning(f"Python syntax error in {filename}: {e}")
            return {'success': False, 'error': f'Syntax error: {e}', 'filename': filename}
        except Exception as e:
            logger.error(f"AST analysis error in {filename}: {e}")
            return {'success': False, 'error': str(e), 'filename': filename}
    
    def analyze_javascript_patterns(self, content: str, filename: str) -> Dict[str, Any]:
        """Analyze JavaScript/TypeScript code using pattern matching"""
        lines = content.split('\n')
        total_lines = len([line for line in lines if line.strip()])
        
        # Count different constructs
        functions = 0
        classes = 0
        complexity = 1
        branches = 0
        loops = 0
        imports = 0
        
        function_patterns = [
            r'function\s+\w+',
            r'const\s+\w+\s*=\s*\(',
            r'let\s+\w+\s*=\s*\(',
            r'var\s+\w+\s*=\s*\(',
            r'=>\s*{',
            r'async\s+function',
        ]
        
        control_patterns = [
            r'\bif\s*\(',
            r'\bwhile\s*\(',
            r'\bfor\s*\(',
            r'\bswitch\s*\(',
            r'\btry\s*{',
            r'\bcatch\s*\(',
        ]
        
        import_patterns = [
            r'import\s+',
            r'require\s*\(',
            r'from\s+[\'"]'
        ]
        
        class_patterns = [
            r'class\s+\w+',
            r'interface\s+\w+'
        ]
        
        for line in lines:
            line_lower = line.lower()
            
            # Count functions
            for pattern in function_patterns:
                if re.search(pattern, line):
                    functions += 1
                    complexity += 1
                    break
            
            # Count control structures
            for pattern in control_patterns:
                if re.search(pattern, line):
                    complexity += 1
                    if 'if' in pattern or 'switch' in pattern:
                        branches += 1
                    elif 'while' in pattern or 'for' in pattern:
                        loops += 1
                    break
            
            # Count imports
            for pattern in import_patterns:
                if re.search(pattern, line):
                    imports += 1
                    break
            
            # Count classes
            for pattern in class_patterns:
                if re.search(pattern, line):
                    classes += 1
                    break
        
        # Calculate repetitive patterns
        line_hashes = [hashlib.md5(line.strip().encode()).hexdigest() 
                      for line in lines if line.strip()]
        unique_lines = len(set(line_hashes))
        repetitive_ratio = 1 - (unique_lines / len(line_hashes)) if line_hashes else 0
        
        return {
            'success': True,
            'filename': filename,
            'language': 'javascript' if filename.endswith('.js') else 'typescript',
            'cyclomatic_complexity': complexity,
            'function_count': functions,
            'class_count': classes,
            'branching_factor': branches,
            'loop_count': loops,
            'import_count': imports,
            'total_lines': total_lines,
            'repetitive_patterns': repetitive_ratio,
            'complexity_per_function': complexity / max(functions, 1)
        }
    
    def analyze_generic_file(self, content: str, filename: str) -> Dict[str, Any]:
        """Enhanced generic analysis for other languages"""
        lines = content.split('\n')
        total_lines = len([line for line in lines if line.strip()])
        
        # Calculate repetitive patterns
        line_hashes = [hashlib.md5(line.strip().encode()).hexdigest() 
                      for line in lines if line.strip()]
        unique_lines = len(set(line_hashes))
        repetitive_ratio = 1 - (unique_lines / len(line_hashes)) if line_hashes else 0
        
        # Enhanced pattern counting for different languages
        function_patterns = [
            'function', 'def ', 'void ', 'int ', 'class ', 'public ', 'private ',
            'method', 'proc', 'sub ', 'fun ', 'func ', '()', 'main(', 'static'
        ]
        
        control_patterns = [
            'if ', 'else', 'while', 'for', 'switch', 'case', 'try', 'catch',
            'loop', 'repeat', 'until', 'when', 'unless'
        ]
        
        function_count = 0
        control_count = 0
        
        content_lower = content.lower()
        for pattern in function_patterns:
            function_count += content_lower.count(pattern)
        
        for pattern in control_patterns:
            control_count += content_lower.count(pattern)
        
        # Estimate complexity based on patterns
        estimated_complexity = max(1, min(function_count + control_count, 15))
        
        return {
            'success': True,
            'filename': filename,
            'language': 'other',
            'cyclomatic_complexity': estimated_complexity,
            'function_count': max(1, function_count // 2),  # Rough estimate
            'total_lines': total_lines,
            'repetitive_patterns': repetitive_ratio,
            'estimated_analysis': True
        }
    
    def calculate_complexity_score(self, file_analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate complexity score from analyzed files"""
        if not file_analyses:
            return {
                'overall_score': 50.0,
                'files_analyzed': 0,
                'analysis': 'No analyzable files found'
            }
        
        successful_analyses = [analysis for analysis in file_analyses if analysis.get('success', False)]
        
        if not successful_analyses:
            return {
                'overall_score': 30.0,
                'files_analyzed': 0,
                'analysis': 'All file analyses failed'
            }
        
        total_score = 0
        file_scores = []
        
        for analysis in successful_analyses:
            complexity = analysis['cyclomatic_complexity']
            functions = analysis['function_count']
            repetitive = analysis['repetitive_patterns']
            total_lines = analysis['total_lines']
            
            # Enhanced V2 scoring logic
            if total_lines > 1000 and complexity < 10:
                # Penalize large files with low complexity
                file_score = max(20, 60 - (total_lines / 100))
                logger.info(f"Penalizing {analysis['filename']}: large file ({total_lines} lines) with low complexity ({complexity})")
            else:
                # Reward appropriate complexity
                if functions > 0:
                    complexity_per_function = complexity / functions
                    if 2 <= complexity_per_function <= 10:  # Good complexity range
                        file_score = 85
                    elif complexity_per_function > 15:  # Too complex
                        file_score = 45
                    elif complexity_per_function < 1.5:  # Too simple
                        file_score = 55
                    else:
                        file_score = 70
                else:
                    # No functions - likely a script or config
                    if complexity > 5:
                        file_score = 60
                    else:
                        file_score = 40
            
            # Penalize repetitive patterns
            file_score -= (repetitive * 25)
            
            # Bonus for good structure
            if analysis.get('class_count', 0) > 0 and functions > 0:
                file_score += 10  # Bonus for OOP structure
            
            file_score = max(file_score, 10)  # Minimum score
            file_scores.append(file_score)
            total_score += file_score
            
            logger.info(f"File analysis: {analysis['filename']} - complexity={complexity}, functions={functions}, score={file_score:.1f}")
        
        overall_score = total_score / len(successful_analyses)
        
        return {
            'overall_score': min(overall_score, 100),
            'files_analyzed': len(successful_analyses),
            'file_scores': file_scores,
            'detailed_analyses': successful_analyses,
            'analysis': f'Analyzed {len(successful_analyses)} files successfully'
        }
    
    def analyze_commit_timing_regularity(self, repo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze commit timing for bot detection"""
        commits_data = repo_data.get('defaultBranchRef', {}).get('target', {}).get('history', {}).get('edges', [])
        
        if len(commits_data) < 5:
            return {
                'regularity_score': 0.0,
                'commit_count': len(commits_data),
                'analysis': 'Insufficient commits for timing analysis'
            }
        
        commit_times = []
        for edge in commits_data:
            commit = edge['node']
            try:
                commit_date = datetime.fromisoformat(commit['committedDate'].replace('Z', '+00:00'))
                commit_times.append(commit_date)
            except:
                continue
        
        if len(commit_times) < 5:
            return {
                'regularity_score': 0.0,
                'commit_count': len(commit_times),
                'analysis': 'Insufficient valid commit timestamps'
            }
        
        # Calculate intervals
        intervals = []
        for i in range(1, len(commit_times)):
            interval = abs((commit_times[i-1] - commit_times[i]).total_seconds())
            intervals.append(interval)
        
        if not intervals:
            return {
                'regularity_score': 0.0,
                'commit_count': len(commit_times),
                'analysis': 'Could not calculate intervals'
            }
        
        try:
            std_dev = statistics.stdev(intervals)
            mean_interval = statistics.mean(intervals)
            
            if mean_interval > 0:
                regularity_ratio = std_dev / mean_interval
                
                # V2 statistical bot detection
                if regularity_ratio < 0.05:
                    regularity_score = 95.0
                    analysis = "Highly regular timing - potential bot activity"
                elif regularity_ratio < 0.1:
                    regularity_score = 80.0
                    analysis = "Regular timing - suspicious activity"
                elif regularity_ratio < 0.3:
                    regularity_score = 50.0
                    analysis = "Moderately regular timing"
                else:
                    regularity_score = 10.0
                    analysis = "Natural timing variation - human-like"
                
                return {
                    'regularity_score': regularity_score,
                    'regularity_ratio': regularity_ratio,
                    'std_dev_hours': std_dev / 3600,
                    'mean_interval_hours': mean_interval / 3600,
                    'commit_count': len(commit_times),
                    'analysis': analysis
                }
        except:
            pass
        
        return {
            'regularity_score': 0.0,
            'commit_count': len(commit_times),
            'analysis': 'Statistical analysis failed'
        }
    
    async def analyze_repository(self, repo_name: str) -> Dict[str, Any]:
        """Analyze a repository with enhanced file discovery"""
        owner, repo = repo_name.split('/')
        
        try:
            print(f"  📡 Fetching repository data...")
            repo_data = await self.fetch_repository_data(owner, repo)
            
            print(f"  🔍 Discovering analyzable files (enhanced search)...")
            analyzable_files = self.discover_analyzable_files(repo_data)
            
            if not analyzable_files:
                print(f"  ⚠️  No analyzable files found in any directory")
                complexity_analysis = {
                    'overall_score': 40.0,
                    'files_analyzed': 0,
                    'analysis': 'No analyzable source files found in any directory'
                }
            else:
                print(f"  🧠 Analyzing {len(analyzable_files)} files...")
                
                # Analyze each file
                file_analyses = []
                for location, filename, content, size in analyzable_files:
                    print(f"    📄 Analyzing {location}/{filename} ({size} bytes)")
                    
                    if filename.endswith('.py'):
                        analysis = self.analyze_python_ast(content, f"{location}/{filename}")
                    elif filename.endswith(('.js', '.ts', '.jsx', '.tsx')):
                        analysis = self.analyze_javascript_patterns(content, f"{location}/{filename}")
                    else:
                        # Enhanced generic analysis
                        analysis = self.analyze_generic_file(content, f"{location}/{filename}")
                    
                    file_analyses.append(analysis)
                
                # Calculate overall complexity score
                complexity_analysis = self.calculate_complexity_score(file_analyses)
            
            print(f"  🤖 Analyzing commit patterns...")
            timing_analysis = self.analyze_commit_timing_regularity(repo_data)
            
            # Basic repository info
            stars = repo_data.get('stargazerCount', 0)
            forks = repo_data.get('forkCount', 0)
            language = repo_data.get('primaryLanguage', {}).get('name', 'Unknown')
            description = repo_data.get('description', 'No description')
            
            # Calculate scores using actual analysis
            complexity_score = complexity_analysis['overall_score']
            timing_regularity = timing_analysis['regularity_score']
            commit_count = timing_analysis.get('commit_count', 0)
            
            # Enhanced scoring with actual file analysis
            if complexity_analysis['files_analyzed'] > 0:
                # Real analysis available
                quality_score = min(complexity_score + (stars / 5), 100)
            else:
                # No files analyzed - lower quality score
                quality_score = min(40 + (stars / 10), 60)
            
            # Improved Activity Score (based on commit frequency and recency)
            if commit_count == 0:
                activity_score = 10  # No commits = very low activity
            elif commit_count < 5:
                activity_score = 30 + (commit_count * 5)  # 35-50 for few commits
            elif timing_regularity > 80:
                activity_score = 40  # High regularity = bot-like, lower activity score
            elif timing_regularity > 50:
                activity_score = 60  # Moderate regularity
            elif timing_regularity > 10:
                activity_score = 80  # Natural timing = good activity
            else:
                # Low regularity or insufficient data - base on commit count
                if commit_count > 50:
                    activity_score = 85
                elif commit_count > 20:
                    activity_score = 75
                elif commit_count > 10:
                    activity_score = 65
                else:
                    activity_score = 50
            
            # Improved Authenticity Score (inverse of bot detection)
            if commit_count < 5:
                authenticity_score = 70  # Insufficient data - neutral score
            elif timing_regularity > 80:
                authenticity_score = 20  # Highly regular = likely bot
            elif timing_regularity > 50:
                authenticity_score = 40  # Moderately regular = suspicious
            elif timing_regularity > 10:
                authenticity_score = 90  # Natural timing = highly authentic
            else:
                authenticity_score = 85  # Low regularity = likely human
            
            # Add some randomness based on repository characteristics
            if stars > 100:
                activity_score = min(activity_score + 10, 100)  # Popular repos get activity boost
            if stars > 1000:
                authenticity_score = min(authenticity_score + 5, 100)  # Very popular = more authentic
            
            overall_score = (quality_score * 0.4 + activity_score * 0.35 + authenticity_score * 0.25)
            
            return {
                "success": True,
                "repository": repo_name,
                "overall_score": round(overall_score, 1),
                "quality_score": round(quality_score, 1),
                "activity_score": round(activity_score, 1),
                "authenticity_score": round(authenticity_score, 1),
                "v2_analysis": {
                    "complexity_analysis": complexity_analysis,
                    "timing_analysis": timing_analysis,
                    "files_discovered": len(analyzable_files)
                },
                "basic_info": {
                    "stars": stars,
                    "forks": forks,
                    "language": language,
                    "description": description
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "repository": repo_name,
                "error": str(e)
            }