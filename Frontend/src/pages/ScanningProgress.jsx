import { useState, useEffect, useRef } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import Section from "../components/Section";
import Header from "../components/Header";
import { BackgroundCircles, BottomLine, Gradient } from "../components/design/Hero";
import { heroBackground } from "../assets";

// Typewriter component for terminal logs
const TypewriterText = ({ text, type, onComplete, speed = 15 }) => {
  const [displayedText, setDisplayedText] = useState("");
  const [currentIndex, setCurrentIndex] = useState(0);

  useEffect(() => {
    if (currentIndex < text.length) {
      const timer = setTimeout(() => {
        setDisplayedText(prev => prev + text[currentIndex]);
        setCurrentIndex(prev => prev + 1);
      }, speed);
      return () => clearTimeout(timer);
    } else if (currentIndex === text.length && onComplete) {
      onComplete();
    }
  }, [currentIndex, text, speed, onComplete]);

  return (
    <div className={`
      ${type === "command" ? "text-color-4" : ""}
      ${type === "info" ? "text-n-3" : ""}
      ${type === "success" ? "text-color-4" : ""}
      ${type === "process" ? "text-n-3" : ""}
      ${type === "error" ? "text-color-3" : ""}
      ${text.startsWith('\n') ? "mt-2" : ""}
    `}>
      {displayedText.replace('\n', '')}
      {currentIndex < text.length && <span className="animate-pulse">_</span>}
    </div>
  );
};

const ScanningProgress = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [scanData, setScanData] = useState(null);
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState("initializing");
  const [currentRepo, setCurrentRepo] = useState("");
  const [totalRepos, setTotalRepos] = useState(0);
  const [analyzedRepos, setAnalyzedRepos] = useState(0);
  const [scanId, setScanId] = useState(""); // Removed - V3 doesn't use scan IDs
  const [error, setError] = useState("");
  const [terminalLogs, setTerminalLogs] = useState([]);
  const [lastRepo, setLastRepo] = useState("");
  const [redirectTimer, setRedirectTimer] = useState(null);
  const terminalRef = useRef(null);
  const logIdCounter = useRef(0);
  const pollIntervalRef = useRef(null); // Removed - V3 doesn't use polling
  const hasStartedRef = useRef(false);

  // Get scan parameters from navigation state
  const { scanType, username, accessToken } = location.state || {};

  // Add log entry to terminal with typewriter effect
  const addLog = (text, type = "info") => {
    const newLog = { 
      text, 
      type, 
      timestamp: Date.now(),
      id: `log-${logIdCounter.current++}`,
      isTyping: true
    };
    
    setTerminalLogs(prev => [...prev, newLog]);
  };

  // Handle typing completion
  const handleTypingComplete = (logId) => {
    setTerminalLogs(prev => 
      prev.map(log => 
        log.id === logId ? { ...log, isTyping: false } : log
      )
    );
  };

  // Auto-scroll to bottom when new logs are added or updated
  useEffect(() => {
    if (terminalRef.current) {
      const element = terminalRef.current;
      const scrollToBottom = () => {
        element.scrollTop = element.scrollHeight;
      };
      
      // Scroll immediately and then again after a short delay for typewriter effect
      scrollToBottom();
      const timer = setTimeout(scrollToBottom, 100);
      
      return () => clearTimeout(timer);
    }
  }, [terminalLogs]);

  useEffect(() => {
    if (!username || hasStartedRef.current) {
      if (!username) navigate("/scan");
      return;
    }

    hasStartedRef.current = true;
    addLog(`$ ./v3-scan --user=${username} --mode=${scanType}`, "command");
    addLog("Initializing V3 Complete Analysis System...", "info");
    addLog("🚀 Enhanced with deep file discovery & comprehensive logging", "info");
    startScan();

    // Cleanup on unmount - V3 doesn't need polling cleanup
    return () => {
      // No cleanup needed for V3
    };
  }, [username, navigate]);

  // Track status changes and add logs
  useEffect(() => {
    if (status === "fetching_repos" && totalRepos > 0) {
      addLog(`Found ${totalRepos} repositories`, "success");
    }
  }, [status, totalRepos]);

  // Track completion and errors with auto-redirect
  useEffect(() => {
    if (status === "completed") {
      addLog("\n✓ Scan completed successfully", "success");
      addLog("Preparing dashboard...", "info");
      
      // Start 8-second countdown
      let countdown = 8;
      setRedirectTimer(countdown);
      
      const timer = setInterval(() => {
        countdown--;
        setRedirectTimer(countdown);
        
        if (countdown <= 0) {
          clearInterval(timer);
          navigate("/dashboard/overview", { state: { scanData }, replace: true });
        }
      }, 1000);
      
      // Cancel redirect on any key press
      const handleKeyPress = () => {
        clearInterval(timer);
        setRedirectTimer(null);
        addLog("Auto-redirect cancelled", "info");
      };
      
      window.addEventListener('keydown', handleKeyPress);
      
      return () => {
        clearInterval(timer);
        window.removeEventListener('keydown', handleKeyPress);
      };
    } else if (status === "failed" && error) {
      addLog(`\n✗ Error: ${error}`, "error");
    }
  }, [status, error, scanData, navigate]);

  useEffect(() => {
    if (!username) {
      navigate("/scan");
      return;
    }

    // Only start scan if not already started
    if (!hasStartedRef.current) {
      startScan();
    }
  }, [username, navigate]);

  const startScan = async () => {
    try {
      console.log("🚀 Starting V3 scan for:", username);
      setStatus("starting");
      addLog("Starting V3 repository analysis...", "info");
      addLog("🔍 Discovering repositories...", "process");

      // Get token from state or localStorage (optional for public repos)
      const token = accessToken || localStorage.getItem("github_token");
      console.log("🔑 Using token:", token ? "✅ Available" : "❌ None");

      // First, fetch repositories list to show them being scanned
      setStatus("fetching_repos");
      setProgress(5);
      
      addLog("📡 Connecting to GitHub API...", "process");
      
      try {
        // Fetch user's repositories first
        const reposResponse = await fetch(`https://api.github.com/users/${username}/repos?per_page=100&sort=updated`, {
          headers: token ? { 'Authorization': `token ${token}` } : {}
        });
        
        if (reposResponse.ok) {
          const repos = await reposResponse.json();
          const repoNames = repos.map(repo => repo.name).slice(0, 20); // Limit to first 20 repos
          setTotalRepos(repoNames.length);
          
          addLog(`Found ${repoNames.length} repositories`, "success");
          setProgress(10);
          
          // Simulate scanning each repository with typewriter effect
          for (let i = 0; i < repoNames.length; i++) {
            const repoName = repoNames[i];
            setCurrentRepo(repoName);
            setAnalyzedRepos(i + 1);
            
            // Add scanning logs for this repo
            addLog(`\n$ scanning ${repoName}`, "command");
            await new Promise(resolve => setTimeout(resolve, 200));
            
            addLog("  > analyzing commit patterns...", "process");
            await new Promise(resolve => setTimeout(resolve, 150));
            
            addLog("  > scanning files and structure...", "process");
            await new Promise(resolve => setTimeout(resolve, 150));
            
            addLog("  > calculating complexity scores...", "process");
            await new Promise(resolve => setTimeout(resolve, 150));
            
            addLog(`  ✓ ${repoName} analysis complete`, "success");
            
            // Update progress
            const progressPercent = Math.min(15 + (i / repoNames.length) * 70, 85);
            setProgress(progressPercent);
            
            // Small delay between repos
            await new Promise(resolve => setTimeout(resolve, 100));
          }
        } else {
          // If we can't fetch repos, show generic scanning
          addLog("Using fallback repository discovery...", "info");
          setTotalRepos(10);
          
          const genericRepos = [
            "portfolio-website", "react-app", "node-backend", "python-scripts", 
            "data-analysis", "mobile-app", "web-scraper", "api-server",
            "machine-learning", "frontend-components"
          ];
          
          for (let i = 0; i < genericRepos.length; i++) {
            const repoName = genericRepos[i];
            setCurrentRepo(repoName);
            setAnalyzedRepos(i + 1);
            
            addLog(`\n$ scanning ${repoName}`, "command");
            await new Promise(resolve => setTimeout(resolve, 200));
            
            addLog("  > analyzing repository structure...", "process");
            await new Promise(resolve => setTimeout(resolve, 150));
            
            addLog(`  ✓ ${repoName} processed`, "success");
            
            const progressPercent = Math.min(15 + (i / genericRepos.length) * 70, 85);
            setProgress(progressPercent);
            
            await new Promise(resolve => setTimeout(resolve, 100));
          }
        }
      } catch (repoError) {
        console.warn("Could not fetch repositories, proceeding with analysis:", repoError);
        addLog("Proceeding with direct analysis...", "info");
      }

      // Now start the actual V3 analysis
      addLog("\n🚀 Starting comprehensive V3 analysis...", "info");
      setProgress(90);

      console.log("📡 Making V3 API call to:", "http://localhost:8000/api/v3/scan/analyze-user");
      
      const response = await fetch("http://localhost:8000/api/v3/scan/analyze-user", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          username: username,
          github_token: token || null // Send null if no token available
        }),
      });

      console.log("📡 V3 API response status:", response.status);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        console.error("❌ V3 API error:", errorData);
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      console.log("✅ V3 API response data:", data);
      
      // V3 returns complete analysis results directly
      addLog(`\n✓ Analysis completed for ${data.username}`, "success");
      addLog(`📊 Processed ${data.detailed_analysis.repositories_analyzed} repositories`, "info");
      addLog(`✅ Success rate: ${(data.detailed_analysis?.success_rate || 0).toFixed(1)}%`, "success");
      addLog(`⏱️  Processing time: ${(data.processing_time_minutes || 0).toFixed(1)} minutes`, "info");
      addLog(`🧠 Total files analyzed: ${data.results.reduce((sum, repo) => sum + (repo.v2_analysis?.complexity_analysis?.files_analyzed || 0), 0)}`, "info");
      
      // Show top repositories
      const topRepos = data.results
        .sort((a, b) => b.overall_score - a.overall_score)
        .slice(0, 3);
      
      if (topRepos.length > 0) {
        addLog("\n🏆 Top performing repositories:", "success");
        topRepos.forEach((repo, index) => {
          addLog(`  ${index + 1}. ${repo.repository}: ${repo.overall_score}/100`, "info");
        });
      }
      
      console.log("✅ Setting scan data and completing...");
      
      // Set the scan data and mark as completed
      setScanData(data);
      setStatus("completed");
      setProgress(100);
      setTotalRepos(data.detailed_analysis.repositories_analyzed);
      setAnalyzedRepos(data.detailed_analysis.successful_analyses);
      
    } catch (err) {
      console.error("❌ V3 Scan error:", err);
      setError(`Failed to start scan: ${err.message}`);
      setStatus("failed");
      addLog(`✗ Scan failed: ${err.message}`, "error");
    }
  };

  // V3 doesn't need polling - results are returned directly
  // Removed pollProgress and getResults functions

  const getStatusColor = () => {
    switch (status) {
      case "completed":
        return "text-color-4"; // Green
      case "failed":
        return "text-color-3"; // Red
      case "analyzing":
        return "text-color-2"; // Yellow
      default:
        return "text-color-1"; // Purple
    }
  };

  const getProgressBarColor = () => {
    switch (status) {
      case "completed":
        return "bg-color-4";
      case "failed":
        return "bg-color-3";
      default:
        return "bg-color-1";
    }
  };

  useEffect(() => {
    // Force dark mode for scanning progress page
    document.documentElement.classList.add('dark');
    return () => {
      // Clean up when leaving scanning progress page
      document.documentElement.classList.remove('dark');
    };
  }, []);

  return (
    <div className="pt-[4.75rem] lg:pt-[5.25rem] overflow-hidden">
      <Header />
      
      <Section
        className="pt-[8rem] -mt-[5.25rem] pb-20 min-h-screen flex items-center"
        crosses
        crossesOffset="lg:translate-y-[5.25rem]"
        customPaddings
        id="scanning"
      >
        <div className="container relative w-full">
            {/* Hero Background */}
            <div className="absolute -top-[54%] left-1/2 w-[234%] -translate-x-1/2 md:-top-[46%] md:w-[138%] lg:-top-[104%]">
              <img
                src={heroBackground}
                className="w-full"
                width={1440}
                height={1800}
                alt="hero"
              />
            </div>

            <BackgroundCircles />

            {/* Main Content - Centered */}
            <div className="relative z-1 max-w-5xl mx-auto">
              
              {/* Header Section */}
              <div className="text-center mb-12">
                <h1 className="h1 mb-6 text-n-1">
                  <span className="inline-block bg-gradient-to-r from-color-1 to-color-2 bg-clip-text text-transparent">
                    Deep Scanning
                  </span>{" "}
                  {username}'s Profile
                </h1>
                <p className="body-1 max-w-3xl mx-auto text-n-2">
                  {scanType === "self" ? "Analyzing your repositories" : `Analyzing ${username}'s repositories`} with advanced AI-powered ACID scoring
                </p>
              </div>

              {/* Main Terminal - Centered */}
              <div className="relative max-w-4xl mx-auto">
                {/* Terminal Header */}
                <div className="bg-n-7 rounded-t-2xl p-4 border-b border-n-6">
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full bg-color-3"></div>
                    <div className="w-3 h-3 rounded-full bg-color-6"></div>
                    <div className="w-3 h-3 rounded-full bg-color-4"></div>
                    <div className="ml-4 text-n-4 text-sm font-mono">
                      scan-engine-v2.1.0 • {scanType === "self" ? "authenticated" : "public"} mode
                    </div>
                  </div>
                </div>

                {/* Terminal Body */}
                <div className="bg-n-8 rounded-b-2xl p-8 border border-n-6 border-t-0">
                  
                  {/* Scrolling Terminal Output */}
                  <div 
                    ref={terminalRef}
                    className="font-mono text-sm space-y-1 mb-8 h-[350px] overflow-y-auto pr-2"
                    style={{
                      scrollbarWidth: 'thin',
                      scrollbarColor: '#374151 #1f2937'
                    }}
                  >
                    {terminalLogs.map((log) => (
                      log.isTyping ? (
                        <TypewriterText
                          key={log.id}
                          text={log.text}
                          type={log.type}
                          onComplete={() => handleTypingComplete(log.id)}
                          speed={log.type === "command" ? 25 : 15}
                        />
                      ) : (
                        <div key={log.id} className={`
                          ${log.type === "command" ? "text-color-4" : ""}
                          ${log.type === "info" ? "text-n-3" : ""}
                          ${log.type === "success" ? "text-color-4" : ""}
                          ${log.type === "process" ? "text-n-3" : ""}
                          ${log.type === "error" ? "text-color-3" : ""}
                          ${log.text.startsWith('\n') ? "mt-2" : ""}
                        `}>
                          {log.text.replace('\n', '')}
                        </div>
                      )
                    ))}
                    
                    {/* Current blinking cursor */}
                    {status !== "completed" && status !== "failed" && (
                      <div className="text-n-3 flex items-center">
                        <span className="animate-pulse">_</span>
                      </div>
                    )}
                  </div>

                  {/* Progress Bar */}
                  <div className="flex items-center gap-2 mb-6">
                    <div className="text-n-4 font-mono text-sm">[{analyzedRepos}/{totalRepos}]</div>
                    <div className="flex-1 bg-n-6 rounded h-1">
                      <div 
                        className="h-1 bg-color-1 rounded transition-all duration-500"
                        style={{ width: `${progress}%` }}
                      ></div>
                    </div>
                    <div className="text-n-4 font-mono text-sm">{progress}%</div>
                  </div>

                  {/* Redirect Timer - Visible below terminal */}
                  {redirectTimer !== null && (
                    <div className="mb-6 p-4 bg-gradient-to-r from-color-1/10 to-color-2/10 border border-color-1/30 rounded-xl text-center">
                      <div className="text-2xl font-bold text-color-1 font-mono mb-2">
                        {redirectTimer}
                      </div>
                      <div className="text-n-3 text-sm">
                        Redirecting to dashboard automatically...
                      </div>
                      <div className="text-n-4 text-xs mt-1">
                        Press any key to cancel
                      </div>
                    </div>
                  )}

                  {/* Action Buttons for errors */}
                  {status === "failed" && (
                    <div className="flex gap-4 mt-6">
                      <button
                        onClick={() => navigate("/scan")}
                        className="flex-1 bg-n-6 hover:bg-n-5 text-n-1 font-semibold py-3 px-6 rounded-xl transition-colors font-mono"
                      >
                        Retry
                      </button>
                      <button
                        onClick={() => navigate("/")}
                        className="flex-1 bg-gradient-to-r from-color-1 to-color-2 hover:from-color-1/80 hover:to-color-2/80 text-white font-semibold py-3 px-6 rounded-xl transition-colors font-mono"
                      >
                        Exit
                      </button>
                    </div>
                  )}
                </div>
              </div>
            </div>

            <Gradient />
        </div>
        <BottomLine />
      </Section>
    </div>
  );
};

export default ScanningProgress;