"""
AI-Generated Code Detection System
Advanced algorithms to detect AI-generated code patterns and behaviors
"""

import re
from typing import Dict, List, Any, Tuple
from datetime import datetime
import statistics
import logging

logger = logging.getLogger(__name__)


class AICodeDetector:
    """Advanced AI code detection with multiple analysis methods"""
    
    def __init__(self):
        # Common AI-generated code patterns
        self.ai_patterns = [
            # Generic variable names
            r'\b(temp|tmp|data|result|output|input|value|item|element)\d*\b',
            
            # Overly descriptive comments
            r'#\s*(This function|This method|This class).*performs.*',
            r'//\s*(This function|This method|This class).*performs.*',
            
            # Perfect formatting patterns
            r'^\s*#\s*=+\s*$',  # Perfect comment dividers
            r'^\s*//\s*=+\s*$',
            
            # Boilerplate patterns
            r'if\s+__name__\s*==\s*["\']__main__["\']',
            r'console\.log\(["\'].*["\']\)',
            
            # Overly verbose docstrings
            r'"""[\s\S]*?Args:[\s\S]*?Returns:[\s\S]*?"""',
            
            # Perfect error handling
            r'try:\s*\n.*\nexcept\s+Exception\s+as\s+e:\s*\n.*print.*e',
        ]
        
        # AI-typical function/variable naming patterns
        self.ai_naming_patterns = [
            r'\bprocess_.*_data\b',
            r'\bhandle_.*_request\b',
            r'\bgenerate_.*_response\b',
            r'\bcalculate_.*_score\b',
            r'\bvalidate_.*_input\b',
        ]
    
    def analyze_code_patterns(self, code_content: str) -> Dict[str, Any]:
        """Analyze code for AI-generated patterns"""
        if not code_content:
            return {"ai_score": 0, "patterns_found": [], "confidence": "low"}
        
        patterns_found = []
        total_score = 0
        
        # Check for AI patterns
        for pattern in self.ai_patterns:
            matches = re.findall(pattern, code_content, re.MULTILINE | re.IGNORECASE)
            if matches:
                patterns_found.append({
                    "pattern": pattern,
                    "matches": len(matches),
                    "type": "ai_pattern"
                })
                total_score += len(matches) * 10
        
        # Check for AI naming patterns
        for pattern in self.ai_naming_patterns:
            matches = re.findall(pattern, code_content, re.IGNORECASE)
            if matches:
                patterns_found.append({
                    "pattern": pattern,
                    "matches": len(matches),
                    "type": "ai_naming"
                })
                total_score += len(matches) * 15
        
        # Analyze code structure
        structure_score = self._analyze_code_structure(code_content)
        total_score += structure_score
        
        # Normalize score (0-100)
        ai_score = min(100, total_score)
        
        # Determine confidence
        if ai_score > 70:
            confidence = "high"
        elif ai_score > 40:
            confidence = "medium"
        else:
            confidence = "low"
        
        return {
            "ai_score": ai_score,
            "patterns_found": patterns_found,
            "confidence": confidence,
            "structure_score": structure_score
        }
    
    def _analyze_code_structure(self, code_content: str) -> float:
        """Analyze code structure for AI-like patterns"""
        score = 0
        lines = code_content.split('\n')
        
        # Check for overly consistent formatting
        indentation_levels = []
        for line in lines:
            if line.strip():
                indent = len(line) - len(line.lstrip())
                indentation_levels.append(indent)
        
        if len(indentation_levels) > 5:
            # Perfect indentation consistency (AI-like)
            if len(set(indentation_levels)) <= 3:
                score += 20
        
        # Check for overly long variable names (AI tendency)
        long_var_pattern = r'\b[a-zA-Z_][a-zA-Z0-9_]{20,}\b'
        long_vars = re.findall(long_var_pattern, code_content)
        if len(long_vars) > 3:
            score += 15
        
        # Check for excessive comments
        comment_lines = len([line for line in lines if line.strip().startswith('#') or line.strip().startswith('//')])
        total_lines = len([line for line in lines if line.strip()])
        
        if total_lines > 0:
            comment_ratio = comment_lines / total_lines
            if comment_ratio > 0.3:  # More than 30% comments
                score += 25
        
        return score
    
    def analyze_commit_patterns(self, commits: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze commit patterns for AI-generated code indicators"""
        if not commits:
            return {"ai_commit_score": 0, "suspicious_patterns": []}
        
        suspicious_patterns = []
        score = 0
        
        # Extract commit messages
        commit_messages = []
        commit_times = []
        
        for commit in commits:
            try:
                message = commit.get("commit", {}).get("message", "")
                commit_messages.append(message)
                
                commit_date = commit.get("commit", {}).get("author", {}).get("date", "")
                if commit_date:
                    timestamp = datetime.fromisoformat(commit_date.replace('Z', '+00:00'))
                    commit_times.append(timestamp)
            except (KeyError, ValueError):
                continue
        
        # Analyze cos
        ai_commit_patterns = [
            r'^(Add|Update|Fix|Implement|Create)\s+.*\s+(function|method|class|feature)$',
            r'^Initial commit$',
            r'^Update README\.md$',
            r'^Add\s+.*\.py$',
            r'^Implement\s+.*\s+functionality$',
        ]
        
        pattern_matches = 0
        for message in commit_messages:
            for pattern in ai_commit_patterns:
                if re.match(pattern, message, re.IGNORECASE):
                    pattern_matches += 1
                    break
        
        if commit_messages:
            pattern_ratio = pattern_matches / len(commit_messages)
            if pattern_ratio > 0.7:  # More than 70% generic messages
                suspicious_patterns.append("Generic commit messages")
                score += 30
        
        # Analyze commit timing (AI tools often commit at regular intervals)
        if len(commit_times) > 5:
            time_diffs = []
            for i in range(1, len(commit_times)):
                diff = (commit_times[i-1] - commit_times[i]).total_seconds()
                time_diffs.append(abs(diff))
            
            if time_diffs:
                # Check for suspiciously regular intervals
                avg_diff = statistics.mean(time_diffs)
                std_diff = statistics.stdev(time_diffs) if len(time_diffs) > 1 else 0
                
                # Very consistent timing (potential AI)
                if std_diff < avg_diff * 0.1 and avg_diff < 3600:  # Less than 1 hour, very consistent
                    suspicious_patterns.append("Regular commit intervals")
                    score += 25
        
        # Check for bulk commits (AI code generation)
        if len(commits) > 10:
            # Check if many commits happened in a short time
            if commit_times:
                time_span = (max(commit_times) - min(commit_times)).total_seconds()
                commits_per_hour = len(commits) / (time_span / 3600) if time_span > 0 else 0
                
                if commits_per_hour > 10:  # More than 10 commits per hour
                    suspicious_patterns.append("High commit frequency")
                    score += 20
        
        return {
            "ai_commit_score": min(100, score),
            "suspicious_patterns": suspicious_patterns,
            "pattern_ratio": pattern_matches / len(commit_messages) if commit_messages else 0
        }
    
    def analyze_repository_ai_indicators(self, repo_data: Dict[str, Any], 
                                       commits: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Comprehensive AI-generated repository analysis"""
        
        # Analyze repository metadata
        metadata_score = 0
        metadata_indicators = []
        
        # Check for AI-typical repository names
        repo_name = repo_data.get("name", "")
        ai_repo_patterns = [
            r'.*-generator$',
            r'.*-tool$',
            r'.*-helper$',
            r'.*-utility$',
            r'^(my|simple|basic|demo)-.*',
        ]
        
        for pattern in ai_repo_patterns:
            if re.match(pattern, repo_name, re.IGNORECASE):
                metadata_indicators.append(f"AI-typical name pattern: {pattern}")
                metadata_score += 15
                break
        
        # Check description patterns
        description = repo_data.get("description", "")
        if description:
            ai_desc_patterns = [
                r'^A\s+(simple|basic|lightweight)\s+.*\s+(tool|utility|library|framework).*$',
                r'^This\s+(project|repository|tool)\s+(provides|implements|offers).*$',
            ]
            
            for pattern in ai_desc_patterns:
                if re.match(pattern, description, re.IGNORECASE):
                    metadata_indicators.append("Generic description pattern")
                    metadata_score += 10
                    break
        
        # Analyze commit patterns
        commit_analysis = self.analyze_commit_patterns(commits)
        
        # Calculate overall AI probability
        total_score = (
            metadata_score * 0.3 +
            commit_analysis["ai_commit_score"] * 0.7
        )
        
        # Determine AI likelihood
        if total_score > 70:
            likelihood = "high"
        elif total_score > 40:
            likelihood = "medium"
        else:
            likelihood = "low"
        
        return {
            "ai_probability_score": total_score,
            "likelihood": likelihood,
            "metadata_indicators": metadata_indicators,
            "commit_analysis": commit_analysis,
            "confidence_level": self._calculate_confidence(total_score, len(commits))
        }
    
    def _calculate_confidence(self, score: float, commit_count: int) -> str:
        """Calculate confidence level based on score and available data"""
        if commit_count < 5:
            return "low"  # Not enough data
        elif commit_count < 20:
            return "medium" if score > 50 else "low"
        else:
            return "high" if score > 60 else "medium"


# Global detector instance
ai_detector = AICodeDetector()


def detect_ai_generated_code(repo_data: Dict[str, Any], 
                           commits: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Main function to detect AI-generated code in a repository"""
    return ai_detector.analyze_repository_ai_indicators(repo_data, commits)


def analyze_code_authenticity(code_content: str) -> Dict[str, Any]:
    """Analyze code content for authenticity"""
    return ai_detector.analyze_code_patterns(code_content)