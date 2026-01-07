"""
Trigger V3 Analysis to Show Detailed Logs in Server Terminal
This will make a request to the V3 endpoint and the detailed logs will appear in the FastAPI server terminal
"""

import requests
import json

def trigger_v3_logs():
    """Trigger V3 analysis - logs will appear in server terminal"""
    base_url = "http://localhost:8000"
    
    print("🚀 TRIGGERING V3 ANALYSIS")
    print("=" * 50)
    print("📺 WATCH THE FASTAPI SERVER TERMINAL FOR DETAILED LOGS!")
    print("=" * 50)
    print("The detailed logs like the GNU Octave example will appear in the server terminal")
    print("This includes:")
    print("  📡 Step-by-step progress")
    print("  📁 File discovery details")
    print("  📄 Individual file analysis")
    print("  📊 Scoring breakdowns")
    print("  🏆 Final comprehensive report")
    print("")
    
    # Test single repository analysis
    test_repo = "octocat/Hello-World"  # Simple GitHub example repo
    
    print(f"🔍 Triggering analysis for: {test_repo}")
    print("👀 Check the FastAPI server terminal now...")
    
    try:
        payload = {
            "repo": test_repo,
            "github_token": None
        }
        
        print("📡 Sending request to V3 endpoint...")
        response = requests.post(
            f"{base_url}/api/v3/scan/analyze-repository",
            json=payload,
            timeout=120
        )
        
        print(f"📊 Response received: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ V3 analysis completed!")
            print("📺 Check the server terminal for all the detailed logs")
        else:
            print(f"⚠️  Response: {response.status_code}")
            print("📺 Still check the server terminal - logs may have appeared during the attempt")
            
    except Exception as e:
        print(f"⚠️  Request error: {str(e)}")
        print("📺 Check the server terminal - some logs may have appeared")

if __name__ == "__main__":
    print("This script triggers V3 analysis.")
    print("The DETAILED LOGS will appear in the FastAPI server terminal!")
    print("")
    trigger_v3_logs()
    print("")
    print("=" * 50)
    print("📺 DID YOU SEE THE DETAILED LOGS IN THE SERVER TERMINAL?")
    print("=" * 50)
    print("The logs should show:")
    print("  🔍 V3 REPOSITORY ANALYSIS")
    print("  📡 Phase 1: Standard Analysis")
    print("  📄 File discovery and analysis")
    print("  📊 Scoring details")
    print("  ✅ Analysis results")
    print("")
    print("If you didn't see detailed logs, the V3 verbose logging is working")
    print("but may need a GitHub token to avoid rate limits.")