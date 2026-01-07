"""
Deep File Scanner - Recursively discovers files in repositories
Fixes the "No analyzable files found" issue by scanning deeper directory structures
"""

import asyncio
import aiohttp
import os
from typing import Dict, Any, List, Tuple
import logging

logger = logging.getLogger(__name__)

class V3FileDiscoveryScanner:
    """Scanner that recursively discovers files in repository directories"""
    
    def __init__(self, github_token: str = None):
        self.github_token = github_token
        self.max_depth = 3  # Maximum directory depth to scan
        self.max_files_per_repo = 50  # Limit files per repository
    
    async def get_directory_contents(self, owner: str, repo: str, path: str = "") -> List[Dict[str, Any]]:
        """Get contents of a directory using GitHub REST API"""
        headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'Deep-File-Scanner/1.0'
        }
        
        if self.github_token:
            headers['Authorization'] = f'token {self.github_token}'
        
        url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
        
        async with aiohttp.ClientSession(headers=headers) as session:
            try:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.json()
                    elif response.status == 404:
                        return []  # Directory doesn't exist
                    else:
                        logger.warning(f"Failed to get directory contents: {response.status}")
                        return []
            except Exception as e:
                logger.error(f"Error fetching directory {path}: {e}")
                return []
    
    async def get_file_content(self, owner: str, repo: str, file_path: str) -> Tuple[str, int]:
        """Get content of a specific file"""
        headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'Deep-File-Scanner/1.0'
        }
        
        if self.github_token:
            headers['Authorization'] = f'token {self.github_token}'
        
        url = f"https://api.github.com/repos/{owner}/{repo}/contents/{file_path}"
        
        async with aiohttp.ClientSession(headers=headers) as session:
            try:
                async with session.get(url) as response:
                    if response.status == 200:
                        file_data = await response.json()
                        if file_data.get('encoding') == 'base64':
                            import base64
                            content = base64.b64decode(file_data['content']).decode('utf-8', errors='ignore')
                            return content, file_data.get('size', len(content))
                        else:
                            return file_data.get('content', ''), file_data.get('size', 0)
                    else:
                        return '', 0
            except Exception as e:
                logger.error(f"Error fetching file {file_path}: {e}")
                return '', 0
    
    def is_analyzable_file(self, filename: str) -> bool:
        """Check if a file is analyzable - COMPREHENSIVE list"""
        analyzable_extensions = [
            # Programming languages
            '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.cs', '.php', '.rb', '.go', '.rs',
            '.m', '.cc', '.cxx', '.h', '.hpp', '.swift', '.kt', '.scala', '.pl', '.sh', '.bash', '.ps1',
            '.r', '.R', '.dart', '.lua', '.vim', '.sql', '.asm', '.s', '.f', '.f90', '.pas', '.ada',
            '.ml', '.hs', '.clj', '.ex', '.exs', '.erl', '.jl', '.nim', '.cr', '.d', '.zig',
            # Web technologies
            '.html', '.htm', '.css', '.scss', '.sass', '.less', '.vue', '.svelte',
            # Configuration and data
            '.json', '.xml', '.yaml', '.yml', '.toml', '.ini', '.cfg', '.conf',
            # Scripts and automation
            '.bat', '.cmd', '.vbs', '.applescript', '.fish', '.zsh', '.csh', '.tcsh',
            # Mobile development
            '.swift', '.m', '.mm', '.kt', '.kts', '.dart',
            # Game development
            '.cs', '.js', '.ts', '.cpp', '.h', '.hlsl', '.glsl', '.shader',
            # Data science
            '.ipynb', '.rmd', '.qmd', '.jl', '.scala', '.clj'
        ]
        
        return any(filename.lower().endswith(ext) for ext in analyzable_extensions)
    
    def should_scan_directory(self, dir_name: str) -> bool:
        """Check if a directory should be scanned"""
        # Skip common non-source directories
        skip_dirs = {
            'node_modules', '.git', '.svn', '.hg', '__pycache__', '.pytest_cache',
            'build', 'dist', 'target', 'bin', 'obj', '.gradle', '.idea', '.vscode',
            'vendor', 'packages', '.nuget', 'bower_components', '.sass-cache',
            'coverage', '.nyc_output', 'logs', 'tmp', 'temp', '.cache'
        }
        
        return dir_name.lower() not in skip_dirs and not dir_name.startswith('.')
    
    async def scan_directory_recursive(self, owner: str, repo: str, path: str = "", 
                                     depth: int = 0, found_files: List = None) -> List[Tuple[str, str, str, int]]:
        """Recursively scan directories for analyzable files"""
        if found_files is None:
            found_files = []
        
        if depth > self.max_depth or len(found_files) >= self.max_files_per_repo:
            return found_files
        
        contents = await self.get_directory_contents(owner, repo, path)
        
        # Process files first
        for item in contents:
            if len(found_files) >= self.max_files_per_repo:
                break
                
            if item['type'] == 'file' and self.is_analyzable_file(item['name']):
                file_path = item['path']
                file_size = item.get('size', 0)
                
                # Skip very large files (>1MB) to avoid API limits
                if file_size > 1024 * 1024:
                    logger.info(f"Skipping large file: {file_path} ({file_size} bytes)")
                    continue
                
                # Get file content
                content, actual_size = await self.get_file_content(owner, repo, file_path)
                
                if content and len(content.strip()) > 20:  # Minimum content threshold
                    location = path if path else 'root'
                    found_files.append((location, item['name'], content, actual_size))
                    logger.info(f"Found analyzable file: {file_path} ({actual_size} bytes)")
                
                # Rate limiting
                await asyncio.sleep(0.1)
        
        # Then process subdirectories
        for item in contents:
            if len(found_files) >= self.max_files_per_repo:
                break
                
            if item['type'] == 'dir' and self.should_scan_directory(item['name']):
                await self.scan_directory_recursive(owner, repo, item['path'], depth + 1, found_files)
        
        return found_files
    
    async def discover_all_files(self, repo_name: str) -> List[Tuple[str, str, str, int]]:
        """Discover ALL analyzable files in a repository using deep scanning"""
        owner, repo = repo_name.split('/')
        
        print(f"  🔍 Deep scanning repository structure...")
        
        try:
            found_files = await self.scan_directory_recursive(owner, repo)
            
            if found_files:
                print(f"  ✅ Deep scan found {len(found_files)} analyzable files")
                return found_files
            else:
                print(f"  ⚠️  Deep scan found no analyzable files")
                return []
                
        except Exception as e:
            print(f"  ❌ Deep scan failed: {str(e)}")
            return []