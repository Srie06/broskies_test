"""
Test script for scoring modules
"""

from scoring import calculate_importance_score, analyze_commit_behavior
from ai_checker import detect_ai_generated_code
from datetime import datetime

# Test data
test_repo = {
    "stargazers_count": 50,
    "forks_count": 10,
    "watchers_count": 25,
    "size": 1500,
    "description": "A useful Python library",
    "topics": ["python", "library"],
    "has_wiki": True,
    "has_issues": True,
    "fork": False,
    "updated_at": "2024-12-01T10:00:00Z"
}

test_commits = [
    {
        "commit": {
            "author": {"date": "2024-12-01T10:00:00Z"},
            "message": "Initial commit"
        }
    },
    {
        "commit": {
            "author": {"date": "2024-12-02T14:30:00Z"},
            "message": "Add main functionality"
        }
    }
]

if __name__ == "__main__":
    print("Testing scoring modules...")
    
    # Test importance scoring
    importance = calculate_importance_score(test_repo)
    print(f"Importance Score: {importance}")
    
    # Test commit behavior analysis
    behavior = analyze_commit_behavior(test_commits)
    print(f"Commit Behavior: {behavior}")
    
    # Test AI detection
    ai_result = detect_ai_generated_code(test_repo, test_commits)
    print(f"AI Detection: {ai_result}")
    
    print("All tests completed successfully!")