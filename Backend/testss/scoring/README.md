# Advanced GitHub Repository Scoring System

A comprehensive, production-ready system for evaluating GitHub repositories across multiple dimensions: **Quality**, **Activity**, and **Authenticity**.

## 🎯 Overview

This system analyzes GitHub repositories and provides detailed scoring across three main categories:

### 1. **Quality Metrics** (40% weight)
- **Structure Score**: Essential files (README, LICENSE, .gitignore, CI config)
- **Code Quality Score**: Language diversity, repository size, organization
- **Tests Score**: Test directories, frameworks, CI integration
- **Security Score**: Security practices, dependency management, secret detection

### 2. **Activity Metrics** (35% weight)
- **Activity Continuity**: Commit frequency, consistency, project lifespan
- **Commit Style**: Message quality, conventional commits, uniqueness
- **Collaboration**: Contributors, issues, PRs, community engagement
- **Maintenance**: Recent updates, releases, issue management

### 3. **Authenticity Metrics** (25% weight)
- **AI Code Detection**: Heuristics for AI-generated code patterns
- **AI Text Detection**: Analysis of documentation for AI-generated content
- **Documentation Consistency**: Alignment between docs and actual code
- **Bot Activity Detection**: Automated commit patterns
- **Fake Engagement Risk**: Suspicious star/fork patterns

## 🚀 Quick Start

### Installation

```bash
# Install dependencies
pip install -r requirements_scoring.txt

# Set GitHub token (optional but recommended)
export GITHUB_TOKEN="your_github_token_here"
```

### Basic Usage

```python
import asyncio
from scoring.test_score import GitHubAnalyzer

async def analyze_repo():
    async with GitHubAnalyzer("your_github_token") as analyzer:
        result = await analyzer.analyze_repository("microsoft/vscode")
        print(f"Overall Score: {result.overall_score}/100")
        print(f"Explanation: {result.human_readable_explanation}")

asyncio.run(analyze_repo())
```

### CLI Usage

```bash
# Analyze a repository
python test_scoring_system.py microsoft/vscode

# Run full test suite
python test_scoring_system.py
```

### API Usage

```python
from scoring.test_score import create_analysis_endpoint
import uvicorn

app = create_analysis_endpoint()
uvicorn.run(app, host="0.0.0.0", port=8000)

# POST /analyze
# {
#   "repo": "microsoft/vscode",
#   "github_token": "optional_token"
# }
```

## 📊 Scoring Details

### Quality Metrics Breakdown

#### Structure Score (25% of Quality)
- **README files**: 20 points for README.md, 15 for README.txt
- **LICENSE**: 15 points for any license file
- **Essential files**: .gitignore (10pts), CONTRIBUTING.md (8pts), etc.
- **CI/CD**: 15 points for GitHub Actions, Travis, etc.
- **Documentation**: 10 points for docs folder
- **Package management**: 10 points for package.json, requirements.txt, etc.

#### Code Quality Score (30% of Quality)
- **Base score**: 70 points
- **Language diversity**: +10 for 2-4 languages, +5 for 1, -5 for >4
- **Repository size**: +10 for 100KB-50MB, -5 for >100MB
- **Structure**: +10 for good directory organization (src/, lib/, etc.)

#### Tests Score (25% of Quality)
- **Test directories**: 40 points for test/, tests/, __tests__, etc.
- **Test files**: 20 points for files with test patterns
- **Test frameworks**: 20 points for Jest, pytest, etc. configs
- **CI integration**: 20 points for automated testing

#### Security Score (20% of Quality)
- **Base score**: 60 points
- **.gitignore**: +20 points
- **Security policy**: +15 points for SECURITY.md
- **Dependency locks**: +10 points for lock files
- **Suspicious files**: -15 points for exposed secrets

### Activity Metrics Breakdown

#### Activity Continuity (30% of Activity)
- **Recent activity**: 30 points for commits in last 3 months
- **Consistency**: +20 for regular commits
- **Project lifespan**: +25 for >1 year, +15 for >3 months
- **Commit frequency**: +15 for >20 commits, +10 for >5
- **Avoid "dump and run"**: +10 for distributed commits

#### Commit Style (25% of Activity)
- **Base score**: 50 points
- **Message length**: +20 for 20-72 characters, -15 for <10
- **Uniqueness**: +15 for >80% unique messages, -20 for <50%
- **Conventional commits**: +15 for following patterns

#### Collaboration (25% of Activity)
- **Contributors**: 20-50 points based on team size
- **Issues**: Up to 20 points (2 points per issue)
- **Pull requests**: Up to 25 points (3 points per PR)
- **Stars**: Up to 15 points (1 point per 10 stars)
- **Forks**: Up to 10 points (1 point per 5 forks)

#### Maintenance (20% of Activity)
- **Base score**: 50 points
- **Recent updates**: +25 for <30 days, +15 for <90 days, -10 for >1 year
- **Releases**: Up to 20 points (5 points per release)
- **Semantic versioning**: +10 for proper version tags
- **Issue management**: +15 for >80% close rate, +10 for >60%

### Authenticity Metrics Breakdown

#### AI Code Detection (25% of Authenticity)
- **Generic commits**: Detects template-like commit messages
- **Perfect structure**: Flags overly clean, template-like repos
- **README analysis**: Identifies AI-generated documentation patterns
- **Commit timing**: Detects suspiciously regular intervals

#### AI Text Detection (25% of Authenticity)
- **Length analysis**: Flags unusually long documentation
- **Buzzword detection**: Identifies AI-common phrases
- **Repetitive structure**: Detects template-like formatting
- **Formal language**: Flags overly academic writing

#### Documentation Consistency (20% of Authenticity)
- **Technology alignment**: Matches mentioned tech with actual languages
- **File references**: Checks if README mentions actual files/folders
- **Feature claims**: Validates claimed features against code structure

#### Bot Activity Detection (15% of Authenticity)
- **Timing patterns**: Detects regular commit intervals
- **Message uniqueness**: Flags repetitive commit messages
- **Bot patterns**: Identifies automated commit signatures

#### Fake Engagement Risk (15% of Authenticity)
- **Star-to-fork ratio**: Flags unusual ratios (>50:1)
- **Rapid growth**: Detects suspiciously fast star accumulation
- **Round numbers**: Flags perfectly round star counts
- **Age analysis**: Considers repository age vs. engagement

## 🔧 Configuration

All scoring parameters are configurable in `config.py`:

```python
from scoring.config import DEFAULT_CONFIG

# Modify weights
config = DEFAULT_CONFIG
config.OVERALL_WEIGHTS = {
    'quality': 0.50,      # Increase quality importance
    'activity': 0.30,     # Decrease activity importance
    'authenticity': 0.20  # Decrease authenticity importance
}

# Use custom config
analyzer = GitHubAnalyzer(config=config)
```

## 📈 Output Format

```json
{
  "repo": "microsoft/vscode",
  "overall_score": 87.3,
  "quality_score": 92.1,
  "activity_score": 84.7,
  "authenticity_score": 81.2,
  "details": {
    "structure_score": 95.0,
    "code_quality_score": 88.0,
    "tests_score": 90.0,
    "security_hygiene_score": 95.0,
    "activity_continuity_score": 90.0,
    "commit_style_score": 82.0,
    "collaboration_score": 88.0,
    "maintenance_score": 79.0,
    "ai_code_probability": 0.15,
    "ai_text_probability": 0.12,
    "doc_consistency_score": 88.0,
    "bot_like_activity_score": 8.0,
    "fake_engagement_risk": 5.0
  },
  "human_readable_explanation": "This is an excellent repository with high quality across all metrics. Strengths include excellent project structure, good testing coverage, strong security practices. The repository shows consistent development activity and strong community engagement.",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## 🧪 Testing

```bash
# Run comprehensive test suite
python test_scoring_system.py

# Test specific repository
python test_scoring_system.py facebook/react

# Test individual metrics
python -c "
import asyncio
from test_scoring_system import test_individual_metrics
asyncio.run(test_individual_metrics())
"
```

## 🔌 Integration

### FastAPI Integration

```python
from fastapi import FastAPI
from scoring.test_score import create_analysis_endpoint

app = create_analysis_endpoint()

# Add custom endpoints
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

### Batch Processing

```python
async def analyze_multiple_repos(repos: List[str]):
    results = []
    async with GitHubAnalyzer() as analyzer:
        for repo in repos:
            try:
                result = await analyzer.analyze_repository(repo)
                results.append(result)
            except Exception as e:
                print(f"Failed to analyze {repo}: {e}")
    return results
```

## 🎛️ Advanced Features

### Custom AI Detection

```python
class CustomAIDetector:
    async def detect_ai_code(self, code_content: str) -> float:
        # Your custom AI detection logic
        return probability

    async def detect_ai_text(self, text_content: str) -> float:
        # Your custom text detection logic
        return probability

# Integrate custom detector
analyzer = GitHubAnalyzer()
analyzer.ai_detector = CustomAIDetector()
```

### External Static Analysis

```python
# Integrate with SonarQube, CodeClimate, etc.
async def enhanced_code_quality_score(self, repo_data):
    base_score = self._compute_code_quality_score(repo_data)
    
    # Add external analysis
    sonar_score = await self.get_sonarqube_score(repo_data['repo']['full_name'])
    
    return (base_score + sonar_score) / 2
```

## 📚 Architecture

```
scoring/
├── test_score.py          # Main analyzer class
├── config.py              # Configuration and parameters
├── README.md              # This file
└── __init__.py

../
├── test_scoring_system.py # Test suite and CLI
└── requirements_scoring.txt # Dependencies
```

## 🤝 Contributing

1. **Add new metrics**: Extend the `ScoreDetails` dataclass and implement scoring functions
2. **Improve AI detection**: Enhance heuristics or integrate ML models
3. **Add language support**: Extend technology detection mappings
4. **Optimize performance**: Implement caching, parallel processing

## 📄 License

This scoring system is designed to be integrated into your existing project. Adapt the license as needed.

## 🔮 Future Enhancements

- **ML-based AI detection**: Train models on known AI-generated repositories
- **Code complexity analysis**: Integrate AST parsing for deeper code analysis
- **Community health metrics**: Analyze issue response times, contributor diversity
- **Security vulnerability scanning**: Integrate with security databases
- **Performance benchmarking**: Add execution time and resource usage metrics
- **Multi-language support**: Extend beyond English documentation analysis
- **Real-time monitoring**: Track repository changes over time
- **Comparative analysis**: Benchmark against similar repositories

---

**Note**: This is a test implementation. Review and validate all scoring logic before using in production. Consider rate limiting, error handling, and data privacy requirements for your specific use case.