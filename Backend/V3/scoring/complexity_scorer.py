"""
V3 Complexity Scoring Module
Advanced complexity analysis and scoring for V3 system
"""

import ast
import re
from typing import Dict, Any, List

class V3ComplexityScorer:
    """Advanced complexity scoring for V3 system"""
    
    def __init__(self):
        self.language_weights = {
            'python': 1.0,
            'javascript': 0.9,
            'typescript': 0.9,
            'java': 1.1,
            'cpp': 1.2,
            'csharp': 1.0,
            'generic': 0.8
        }
    
    def calculate_python_complexity(self, code: str, filename: str) -> Dict[str, Any]:
        """Calculate Python code complexity using AST analysis"""
        try:
            tree = ast.parse(code)
            
            complexity_visitor = ComplexityVisitor()
            complexity_visitor.visit(tree)
            
            return {
                'filename': filename,
                'language': 'python',
                'complexity': complexity_visitor.complexity,
                'functions': complexity_visitor.function_count,
                'classes': complexity_visitor.class_count,
                'lines_of_code': len(code.splitlines()),
                'score': self._calculate_score(complexity_visitor.complexity, complexity_visitor.function_count)
            }
            
        except Exception as e:
            return self._default_analysis(filename, 'python', str(e))
    
    def calculate_javascript_complexity(self, code: str, filename: str) -> Dict[str, Any]:
        """Calculate JavaScript/TypeScript complexity using pattern analysis"""
        try:
            # Function patterns
            function_patterns = [
                r'function\s+\w+\s*\(',
                r'\w+\s*:\s*function\s*\(',
                r'const\s+\w+\s*=\s*\([^)]*\)\s*=>',
                r'let\s+\w+\s*=\s*\([^)]*\)\s*=>',
                r'var\s+\w+\s*=\s*\([^)]*\)\s*=>'
            ]
            
            functions = 0
            for pattern in function_patterns:
                functions += len(re.findall(pattern, code, re.MULTILINE))
            
            # Complexity indicators
            complexity_patterns = [
                r'if\s*\(',
                r'else\s*if\s*\(',
                r'while\s*\(',
                r'for\s*\(',
                r'switch\s*\(',
                r'case\s+',
                r'catch\s*\(',
                r'try\s*\{'
            ]
            
            complexity = 1  # Base complexity
            for pattern in complexity_patterns:
                complexity += len(re.findall(pattern, code, re.MULTILINE))
            
            return {
                'filename': filename,
                'language': 'javascript',
                'complexity': min(complexity, 15),
                'functions': functions,
                'classes': len(re.findall(r'class\s+\w+', code)),
                'lines_of_code': len(code.splitlines()),
                'score': self._calculate_score(complexity, functions)
            }
            
        except Exception as e:
            return self._default_analysis(filename, 'javascript', str(e))
    
    def calculate_generic_complexity(self, code: str, filename: str) -> Dict[str, Any]:
        """Calculate generic file complexity for other languages"""
        try:
            lines = code.splitlines()
            non_empty_lines = [line for line in lines if line.strip()]
            
            # Basic complexity indicators
            complexity_keywords = [
                'if', 'else', 'while', 'for', 'switch', 'case',
                'try', 'catch', 'function', 'def', 'class'
            ]
            
            complexity = 1
            functions = 0
            
            for line in non_empty_lines:
                line_lower = line.lower()
                for keyword in complexity_keywords:
                    if keyword in line_lower:
                        complexity += 1
                        if keyword in ['function', 'def']:
                            functions += 1
            
            return {
                'filename': filename,
                'language': 'generic',
                'complexity': min(complexity, 15),
                'functions': functions,
                'classes': 0,
                'lines_of_code': len(non_empty_lines),
                'score': self._calculate_score(complexity, functions)
            }
            
        except Exception as e:
            return self._default_analysis(filename, 'generic', str(e))
    
    def _calculate_score(self, complexity: int, functions: int) -> float:
        """Calculate quality score based on complexity and functions"""
        if functions == 0:
            return 40.0
        
        # Base score calculation
        complexity_score = max(0, 100 - (complexity * 3))
        function_bonus = min(functions * 2, 20)
        
        final_score = complexity_score + function_bonus
        return min(max(final_score, 35.0), 100.0)
    
    def _default_analysis(self, filename: str, language: str, error: str) -> Dict[str, Any]:
        """Return default analysis for failed cases"""
        return {
            'filename': filename,
            'language': language,
            'complexity': 1,
            'functions': 0,
            'classes': 0,
            'lines_of_code': 0,
            'score': 40.0,
            'error': error
        }

class ComplexityVisitor(ast.NodeVisitor):
    """AST visitor for Python complexity analysis"""
    
    def __init__(self):
        self.complexity = 1
        self.function_count = 0
        self.class_count = 0
    
    def visit_FunctionDef(self, node):
        self.function_count += 1
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_AsyncFunctionDef(self, node):
        self.function_count += 1
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_ClassDef(self, node):
        self.class_count += 1
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_If(self, node):
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_While(self, node):
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_For(self, node):
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_Try(self, node):
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_ExceptHandler(self, node):
        self.complexity += 1
        self.generic_visit(node)