"""
V3 Detailed Logging Demo
Demonstrates the comprehensive logging system like GNU Octave example
"""

import requests
import json
import os
import time

def demo_v3_detailed_logging():
    """Demo V3 detailed logging with comprehensive output"""
    base_url = "http://localhost:8000"
    
    print("🚀 V3 DETAILED LOGGING DEMONSTRATION")
    print("=" * 70)
    print("This demo shows the V3 system's comprehensive logging capabilities")
    print("Similar to the GNU Octave analysis you showed earlier")
    print("=" * 70)
    
    # Check if GitHub token is available
    github_token = os.getenv('GITHUB_TOKEN')
    if github_token:
        print(f"✅ GitHub token available: {github_token[:8]}...")
        print("   This will enable full analysis without rate limits")
    else:
        print("⚠️  No GitHub token - using public API (may hit rate limits)")
        print("   Set GITHUB_TOKEN environment variable for full demo")
    
    print("\n📺 WATCH THE FASTAPI SERVER TERMINAL FOR DETAILED LOGS!")
    print("=" * 70)
    print("The server terminal will show:")
    print("  🔍 V3 REPOSITORY ANALYSIS header")
    print("  📡 Phase 1: Standard Analysis")
    print("  📄 Individual file analysis with sizes")
    print("  📊 Scoring details for each file")
    print("  ✅ Complete analysis results")
    print("  📈 Final summary statistics")
    print("=" * 70)
    
    # Demo repositories to test
    demo_repos = [
        "octocat/Hello-World",
        "microsoft/vscode",
        "facebook/react"
    ]
    
    print(f"\n🎯 DEMO REPOSITORIES:")
    for i, repo in enumerate(demo_repos, 1):
        print(f"  {i}. {repo}")
    
    print(f"\n📡 Starting V3 analysis demo...")
    print("👀 Switch to the FastAPI server terminal NOW to see detailed logs!")
    print("")
    
    for i, repo in enumerate(demo_repos, 1):
        print(f"🔍 [{i}/{len(demo_repos)}] Analyzing: {repo}")
        print("-" * 50)
        
        try:
            payload = {
                "repo": repo,
                "github_token": github_token
            }
            
            print("📡 Sending V3 analysis request...")
            print("📺 Check server terminal for detailed logs...")
            
            start_time = time.time()
            response = requests.post(
                f"{base_url}/api/v3/scan/analyze-repository",
                json=payload,
                timeout=180
            )
            elapsed = time.time() - start_time
            
            print(f"📊 Response: {response.status_code} (took {elapsed:.1f}s)")
            
            if response.status_code == 200:
                result = response.json()
                print("✅ Analysis completed successfully!")
                print(f"   Overall Score: {result.get('overall_score', 'N/A')}/100")
                
                complexity = result.get('v2_analysis', {}).get('complexity_analysis', {})
                files_analyzed = complexity.get('files_analyzed', 0)
                print(f"   Files Analyzed: {files_analyzed}")
                
                if files_analyzed > 0:
                    print("   📺 Detailed file analysis logs appeared in server terminal!")
                else:
                    print("   ⚠️  No files analyzed (may need GitHub token)")
                    
            elif response.status_code == 400:
                print("⚠️  Rate limit or API error")
                print("   📺 Check server terminal for error details")
                
            else:
                print(f"❌ Analysis failed: {response.status_code}")
                
        except requests.exceptions.Timeout:
            print("⏰ Request timed out")
            print("   📺 Check server terminal - analysis may still be running")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            
        print("")
        
        # Brief pause between requests
        if i < len(demo_repos):
            print("⏱️  Pausing 3 seconds before next analysis...")
            time.sleep(3)
    
    print("=" * 70)
    print("🎉 V3 DETAILED LOGGING DEMO COMPLETE!")
    print("=" * 70)
    print("📺 Did you see the detailed logs in the FastAPI server terminal?")
    print("")
    print("The logs should have shown:")
    print("  ✅ Repository analysis headers")
    print("  ✅ File discovery and analysis details")
    print("  ✅ Individual file scores and complexity")
    print("  ✅ Complete scoring breakdowns")
    print("  ✅ Final analysis results")
    print("")
    print("If you saw these logs, the V3 detailed logging system is working perfectly!")
    print("This is the same level of detail as the GNU Octave example you showed.")

def demo_user_analysis():
    """Demo complete user analysis with detailed logging"""
    base_url = "http://localhost:8000"
    
    print("\n" + "=" * 70)
    print("🚀 V3 COMPLETE USER ANALYSIS DEMO")
    print("=" * 70)
    print("This will show comprehensive user analysis with detailed logging")
    print("Similar to the GNU Octave organization scan")
    print("=" * 70)
    
    test_user = "octocat"  # GitHub's official example user
    github_token = os.getenv('GITHUB_TOKEN')
    
    print(f"👤 Demo user: {test_user}")
    print("📺 WATCH THE SERVER TERMINAL FOR COMPREHENSIVE LOGS!")
    print("")
    print("Expected logs in server terminal:")
    print("  🚀 V3 COMPLETE USER ANALYSIS")
    print("  📡 Step 1: Discovering repositories...")
    print("  🎯 Analyzing X repositories:")
    print("  🔍 [1/X] Analyzing: user/repo")
    print("  📄 File analysis details")
    print("  📊 Scoring breakdowns")
    print("  🏆 Final comprehensive report")
    print("")
    
    try:
        payload = {
            "username": test_user,
            "github_token": github_token
        }
        
        print("📡 Sending complete user analysis request...")
        print("⏰ This may take several minutes...")
        print("📺 Switch to server terminal NOW for detailed logs!")
        
        start_time = time.time()
        response = requests.post(
            f"{base_url}/api/v3/scan/analyze-user",
            json=payload,
            timeout=600  # 10 minute timeout
        )
        elapsed = time.time() - start_time
        
        print(f"\n📊 Response: {response.status_code} (took {elapsed/60:.1f} minutes)")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ COMPLETE USER ANALYSIS SUCCESSFUL!")
            
            insights = result.get('discovery_insights', {})
            detailed = result.get('detailed_analysis', {})
            
            print(f"📁 Total Repositories: {insights.get('total_repositories', 'N/A')}")
            print(f"📈 Analyzed: {detailed.get('repositories_analyzed', 'N/A')}")
            print(f"✅ Successful: {detailed.get('successful_analyses', 'N/A')}")
            print(f"📊 Success Rate: {detailed.get('success_rate', 'N/A'):.1f}%")
            
            print("\n📺 The server terminal should have shown:")
            print("  ✅ Complete step-by-step analysis")
            print("  ✅ Individual repository breakdowns")
            print("  ✅ File-by-file analysis details")
            print("  ✅ Comprehensive final report")
            
        else:
            print(f"⚠️  Analysis response: {response.status_code}")
            print("📺 Check server terminal for detailed error logs")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print("📺 Check server terminal for any partial logs")

if __name__ == "__main__":
    print("🎯 V3 DETAILED LOGGING SYSTEM DEMONSTRATION")
    print("This will trigger V3 analysis and show comprehensive logs")
    print("in the FastAPI server terminal, just like the GNU Octave example.")
    print("")
    
    # Run repository analysis demo
    demo_v3_detailed_logging()
    
    # Ask about user analysis demo
    print("\n" + "=" * 70)
    print("Would you like to see the complete user analysis demo?")
    print("This shows the full GNU Octave-style comprehensive logging.")
    print("Uncomment the line below to run it:")
    print("# demo_user_analysis()")
    print("=" * 70)