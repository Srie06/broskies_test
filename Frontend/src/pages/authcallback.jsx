import { useEffect, useState, useRef } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { useUser } from "../contexts/UserContext";
import Section from "../components/Section";
import Header from "../components/Header";
import { BackgroundCircles, BottomLine, Gradient } from "../components/design/Hero";
import { heroBackground } from "../assets";

const AuthCallback = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { login } = useUser();
  const [status, setStatus] = useState("processing");
  const [message, setMessage] = useState("Processing GitHub authentication...");
  const hasProcessedRef = useRef(false); // Use ref instead of state to persist across re-renders

  useEffect(() => {
    // Force dark mode for auth callback page
    document.documentElement.classList.add('dark');
    return () => {
      // Clean up when leaving auth callback page
      document.documentElement.classList.remove('dark');
    };
  }, []);

  useEffect(() => {
    // Prevent double execution in React StrictMode
    if (hasProcessedRef.current) {
      console.log("AuthCallback: Already processed, skipping");
      return;
    }

    const handleCallback = async () => {
      hasProcessedRef.current = true; // Set flag immediately to prevent re-execution
      console.log("AuthCallback: Processing OAuth callback");
      
      const code = searchParams.get("code");
      const state = searchParams.get("state");
      const error = searchParams.get("error");

      if (error) {
        console.error("OAuth error from GitHub:", error);
        setStatus("error");
        setMessage(`Authentication failed: ${error}`);
        return;
      }

      if (!code) {
        console.error("No authorization code found in URL");
        setStatus("error");
        setMessage("No authorization code received from GitHub");
        return;
      }

      // Check if we already have a valid token (to avoid unnecessary API calls)
      const existingToken = localStorage.getItem("github_token");
      if (existingToken) {
        console.log("AuthCallback: Found existing token, verifying...");
        try {
          const userResponse = await fetch("https://api.github.com/user", {
            headers: {
              "Authorization": `token ${existingToken}`,
              "Accept": "application/vnd.github.v3+json"
            }
          });

          if (userResponse.ok) {
            const userData = await userResponse.json();
            console.log("AuthCallback: Existing token valid, using it for", userData.login);
            setStatus("success");
            setMessage("Authentication successful! Redirecting...");

            setTimeout(() => {
              if (state === "scan_self") {
                console.log("AuthCallback: Redirecting to self scan with existing token");
                navigate("/scanning", {
                  state: {
                    scanType: "self",
                    username: userData.login,
                    githubUrl: null,
                    accessToken: existingToken
                  },
                  replace: true
                });
              } else {
                console.log("AuthCallback: Redirecting to scan page");
                navigate("/scan");
              }
            }, 1000);
            return;
          } else {
            console.log("AuthCallback: Existing token invalid, proceeding with OAuth");
            localStorage.removeItem("github_token");
          }
        } catch (err) {
          console.log("AuthCallback: Error checking existing token, proceeding with OAuth");
          localStorage.removeItem("github_token");
        }
      }

      try {
        setMessage("Exchanging code for access token...");
        console.log("AuthCallback: Exchanging code for token");

        // Test backend connectivity first
        let backendAvailable = false;
        const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";
        console.log("AuthCallback: Testing backend connectivity at:", apiBaseUrl);
        
        try {
          const healthCheck = await fetch(`${apiBaseUrl}/health`, {
            method: "GET",
            signal: AbortSignal.timeout(5000), // Increased to 5 second timeout
            headers: {
              'Accept': 'application/json',
              'Content-Type': 'application/json'
            }
          });
          
          console.log("AuthCallback: Health check response status:", healthCheck.status);
          backendAvailable = healthCheck.ok;
          
          if (backendAvailable) {
            const healthData = await healthCheck.json();
            console.log("AuthCallback: Backend health data:", healthData);
          }
        } catch (healthError) {
          console.error("AuthCallback: Backend connectivity test failed:", healthError);
          console.warn("Backend not available, using client-side OAuth flow:", healthError.message);
          backendAvailable = false;
        }

        if (!backendAvailable) {
          // Fallback: Use GitHub's client-side OAuth flow
          console.log("AuthCallback: Using client-side OAuth flow (no backend)");
          setMessage("Backend server not available. Using direct GitHub authentication...");
          
          // For client-side OAuth, we can't exchange the code for a token
          // Instead, we'll redirect to GitHub with token response type
          setStatus("error");
          setMessage("Backend server is required for secure OAuth flow. Please start the backend server or contact support.");
          return;
        }

        // Exchange code for access token
        const response = await fetch(`${apiBaseUrl}/api/v1/auth/github`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ code }),
        });

        if (!response.ok) {
          const errorText = await response.text();
          console.error("Backend OAuth error:", response.status, errorText);
          throw new Error(`Backend error: ${response.status} - ${errorText}`);
        }

        const data = await response.json();
        console.log("AuthCallback: Received OAuth response");

        if (data.error) {
          throw new Error(data.error_description || data.error);
        }

        const accessToken = data.access_token;
        
        if (!accessToken) {
          console.error("No access token in response:", data);
          throw new Error("No access token received from GitHub OAuth");
        }

        // Store token securely (in production, use httpOnly cookies)
        localStorage.setItem("github_token", accessToken);
        console.log("AuthCallback: Access token stored");

        setMessage("Getting user information...");

        // Get user info
        const userResponse = await fetch("https://api.github.com/user", {
          headers: {
            "Authorization": `token ${accessToken}`,
            "Accept": "application/vnd.github.v3+json"
          }
        });

        if (!userResponse.ok) {
          const errorText = await userResponse.text();
          console.error("GitHub user API error:", userResponse.status, errorText);
          throw new Error(`Failed to get user information: ${userResponse.status} ${userResponse.statusText}`);
        }

        const userData = await userResponse.json();
        console.log("AuthCallback: User data retrieved for", userData.login);

        // Store user data in context
        await login({
          username: userData.login,
          login: userData.login,
          name: userData.name,
          avatar_url: userData.avatar_url,
          bio: userData.bio,
          company: userData.company,
          location: userData.location,
          blog: userData.blog,
          public_repos: userData.public_repos,
          followers: userData.followers,
          following: userData.following,
          created_at: userData.created_at,
          token: accessToken
        });

        setStatus("success");
        setMessage("Authentication successful! Redirecting...");

        // Redirect based on state
        setTimeout(() => {
          if (state === "scan_self") {
            console.log("AuthCallback: Redirecting to self scan");
            navigate("/scanning", {
              state: {
                scanType: "self",
                username: userData.login,
                githubUrl: null,
                accessToken: accessToken
              },
              replace: true
            });
          } else if (state && state.startsWith("scan_other_")) {
            const targetUsername = state.replace("scan_other_", "");
            console.log("AuthCallback: Redirecting to scan other user:", targetUsername);
            navigate("/scanning", {
              state: {
                scanType: "other",
                username: targetUsername,
                githubUrl: `https://github.com/${targetUsername}`,
                accessToken: accessToken
              },
              replace: true
            });
          } else {
            console.log("AuthCallback: No specific state, redirecting to scan page");
            navigate("/scan");
          }
        }, 1500);

      } catch (err) {
        console.error("Auth callback error:", err);
        setStatus("error");
        setMessage(`Authentication failed: ${err.message}`);
      }
    };

    handleCallback();
  }, [searchParams, navigate]);

  const getStatusColor = () => {
    switch (status) {
      case "success":
        return "text-color-4"; // Green
      case "error":
        return "text-color-3"; // Red
      default:
        return "text-color-1"; // Purple
    }
  };

  return (
    <div className="relative min-h-screen overflow-hidden dark">
      {/* Main Background - matches landing page */}
      <div className="fixed inset-0 bg-n-8">
        {/* Primary Gradient Background */}
        <div className="absolute inset-0 bg-gradient-to-br from-n-8 via-n-7 to-n-6" />
        
        {/* Animated Background Orbs with improved positioning */}
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-gradient-to-r from-color-1/20 to-color-2/20 rounded-full blur-3xl animate-pulse animate-float" />
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-gradient-to-r from-color-3/15 to-color-4/15 rounded-full blur-3xl animate-glow" style={{ animationDelay: '2s' }} />
        <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-gradient-to-r from-color-5/10 to-color-6/10 rounded-full blur-3xl animate-pulse" style={{ animationDelay: '4s' }} />
        
        {/* Additional smaller orbs for depth */}
        <div className="absolute top-1/6 right-1/3 w-48 h-48 bg-gradient-to-r from-color-2/10 to-color-3/10 rounded-full blur-2xl animate-float" style={{ animationDelay: '1s' }} />
        <div className="absolute bottom-1/6 left-1/3 w-64 h-64 bg-gradient-to-r from-color-4/8 to-color-5/8 rounded-full blur-2xl animate-glow" style={{ animationDelay: '3s' }} />
        
        {/* Subtle Grid Pattern */}
        <div className="absolute inset-0 bg-[linear-gradient(rgba(255,255,255,0.02)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.02)_1px,transparent_1px)] bg-[size:50px_50px]" />
        
        {/* Radial gradient overlay for depth */}
        <div className="absolute inset-0 bg-radial-gradient from-transparent via-n-8/30 to-n-8/60" />
      </div>

      {/* Content with forced light text colors */}
      <div className="relative z-10 pt-[4.75rem] lg:pt-[5.25rem] text-n-1 auth-callback-page-content">
        <Header />
        
        <Section
          className="pt-[8rem] -mt-[5.25rem] pb-20 min-h-screen flex items-center"
          crosses
          crossesOffset="lg:translate-y-[5.25rem]"
          customPaddings
          id="auth-callback"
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
            <div className="relative z-1 max-w-4xl mx-auto">
              
              {/* Header Section */}
              <div className="text-center mb-12">
                <h1 className="h1 mb-6 text-n-1">
                  <span className="inline-block bg-gradient-to-r from-color-1 to-color-2 bg-clip-text text-transparent">
                    GitHub
                  </span>{" "}
                  Authentication
                </h1>
                <p className="body-1 max-w-3xl mx-auto text-n-2">
                  Securely connecting your GitHub account for repository analysis
                </p>
              </div>

              {/* Modern Terminal-Style Status Card */}
              <div className="relative max-w-2xl mx-auto">
                {/* Terminal Header */}
                <div className="bg-n-7 rounded-t-2xl p-4 border-b border-n-6">
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full bg-color-3"></div>
                    <div className="w-3 h-3 rounded-full bg-color-6"></div>
                    <div className="w-3 h-3 rounded-full bg-color-4"></div>
                    <div className="ml-4 text-n-4 text-sm font-mono">
                      github-auth-v1.0.0 • secure mode
                    </div>
                  </div>
                </div>

                {/* Terminal Body */}
                <div className="bg-n-8 rounded-b-2xl p-8 border border-n-6 border-t-0">
                  
                  {/* Status Display */}
                  <div className="text-center mb-8">
                    <div className="mb-6">
                      {/* Modern Status Icon */}
                      <div className="w-20 h-20 mx-auto mb-4 rounded-full bg-gradient-to-r from-color-1/20 to-color-2/20 border border-color-1/30 flex items-center justify-center">
                        <div className="text-sm font-mono font-bold">
                          {status === "processing" && (
                            <div className="text-color-1">AUTH</div>
                          )}
                          {status === "success" && (
                            <div className="text-color-4">OK</div>
                          )}
                          {status === "error" && (
                            <div className="text-color-3">ERR</div>
                          )}
                        </div>
                      </div>

                      {/* Status Text */}
                      <div className={`text-2xl font-bold mb-3 font-mono ${getStatusColor()}`}>
                        {status === "processing" && "AUTHENTICATING"}
                        {status === "success" && "AUTHENTICATED"}
                        {status === "error" && "FAILED"}
                      </div>
                      
                      {/* Message */}
                      <p className="text-n-3 font-mono text-sm leading-relaxed max-w-md mx-auto">
                        {message}
                      </p>
                    </div>

                    {/* Processing Animation */}
                    {status === "processing" && (
                      <div className="mb-6">
                        <div className="flex justify-center items-center gap-1 mb-3">
                          <div className="w-2 h-2 bg-color-1 rounded-full animate-bounce"></div>
                          <div className="w-2 h-2 bg-color-1 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                          <div className="w-2 h-2 bg-color-1 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                        </div>
                        <div className="w-full bg-n-6 rounded-full h-1">
                          <div className="h-1 bg-gradient-to-r from-color-1 to-color-2 rounded-full animate-pulse w-3/4 transition-all duration-1000"></div>
                        </div>
                      </div>
                    )}

                    {/* Success Animation */}
                    {status === "success" && (
                      <div className="mb-6">
                        <div className="text-color-4 font-mono text-sm mb-2">
                          authentication complete
                        </div>
                        <div className="w-full bg-n-6 rounded-full h-1">
                          <div className="h-1 bg-color-4 rounded-full w-full transition-all duration-500"></div>
                        </div>
                      </div>
                    )}

                    {/* Error State */}
                    {status === "error" && (
                      <div className="mt-8">
                        <div className="text-color-3 font-mono text-sm mb-4">
                          authentication failed
                        </div>
                        <button
                          onClick={() => navigate("/scan")}
                          className="bg-gradient-to-r from-color-1 to-color-2 hover:from-color-1/80 hover:to-color-2/80 text-white font-semibold py-3 px-8 rounded-xl transition-all duration-300 font-mono"
                        >
                          Retry Authentication
                        </button>
                      </div>
                    )}
                  </div>

                  {/* Terminal Footer */}
                  <div className="border-t border-n-6 pt-4 text-center">
                    <div className="text-n-4 text-xs font-mono">
                      Secured by OAuth 2.0 - GitHub API v3
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <Gradient />
          </div>
          <BottomLine />
        </Section>
      </div>
    </div>
  );
};

export default AuthCallback;