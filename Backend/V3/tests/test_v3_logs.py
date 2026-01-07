"""
Test V3 Analysis with Terminal Logs
Shows detailed logging output like the GNU Octave example
"""

import requests
import json
import time

def test_v3_with_logs():
    """Test V3 analysis and show detailed logs in terminal"""
    base_url = "http://localhost:8000"
    
    print("🚀 TESTING V3 ANALYSIS WITH DETAILED LOGS")
    print("=" * 60)
    print("This will show the same detailed logging as GNU Octave example")
    print("=" * 60)
    
    # Test with a user that has repositories
    test_user = "raseen2305"
    
    print(f"👤 Testing user: {test_user}")
    print("📡 Sending V3 analysis request...")
    print("⏰ This will show detailed logs in real-time...")
    print("")
    
    try:
        # Make V3 analysis request
        payload = {
            "username": test_user,
            "github_token": None  # Will use environment token if available
        }
        
        response = requests.post(
            f"{base_url}/api/v3/scan/analyze-user",
            json=payload,
            timeout=600  # 10 minute timeout
        )
        
        print(f"📊 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n✅ V3 ANALYSIS COMPLETED!")
            print("=" * 40)
            
            # Show summary
            insights = result.get('discovery_insights', {})
            detailed = result.get('detailed_analysis', {})
            
            print(f"📁 Total Repositories: {insights.get('total_repositories', 'N/A')}")
            print(f"📈 Analyzed: {detailed.get('repositories_analyzed', 'N/A')}")
            print(f"✅ Successful: {detailed.get('successful_analyses', 'N/A')}")
            print(f"📊 Success Rate: {detailed.get('success_rate', 'N/A'):.1f}%")
            print(f"⏱️  Processing Time: {result.get('processing_time_minutes', 'N/A'):.1f} minutes")
            
            return True
            
        else:
            print(f"❌ V3 Analysis failed!")
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_single_repo_logs():
    """Test single repository analysis with detailed logs"""
    base_url = "http://localhost:8000"
    
    print("\n" + "=" * 60)
    print("🔍 TESTING SINGLE REPOSITORY V3 ANALYSIS")
    print("=" * 60)
    
    test_repo = "raseen2305/BroskiesHub"
    
    print(f"📁 Testing repository: {test_repo}")
    print("📡 Sending V3 repository analysis request...")
    print("")
    
    try:
        payload = {
            "repo": test_repo,
            "github_token": None
        }
        
        response = requests.post(
            f"{base_url}/api/v3/scan/analyze-repository",
            json=payload,
            timeout=300  # 5 minute timeout
        )
        
        print(f"📊 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n✅ REPOSITORY ANALYSIS COMPLETED!")
            print("=" * 40)
            
            # Show results
            print(f"📁 Repository: {result.get('repository', 'N/A')}")
            print(f"🎯 Overall Score: {result.get('overall_score', 'N/A')}/100")
            print(f"💎 Quality Score: {result.get('quality_score', 'N/A')}/100")
            
            complexity = result.get('v2_analysis', {}).get('complexity_analysis', {})
            print(f"📄 Files Analyzed: {complexity.get('files_analyzed', 0)}")
            print(f"🧮 Complexity Score: {complexity.get('overall_score', 0):.1f}/100")
            
            return True
            
        else:
            print(f"❌ Repository analysis failed!")
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    print("🧪 V3 DETAILED LOGGING TEST")
    print("This will trigger V3 analysis and show detailed logs")
    print("The logs will appear in the FastAPI server terminal")
    print("")
    
    # Test single repository first (faster)
    print("Starting with single repository test...")
    repo_success = test_single_repo_logs()
    
    if repo_success:
        print("\n" + "="*60)
        print("✅ Single repository test successful!")
        print("Check the FastAPI server terminal for detailed logs")
        print("="*60)
        
        # Ask if user wants to test full user analysis
        print("\nFull user analysis will take longer and show more detailed logs.")
        print("Check the server terminal to see the detailed logging output!")
        
        # Uncomment the line below to run full user analysis
        # user_success = test_v3_with_logs()
    else:
        print("❌ Single repository test failed")
        print("Check if the V3 server is running on http://localhost:8000")