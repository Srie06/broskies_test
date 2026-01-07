import { useState } from "react";
import { useNavigate } from "react-router-dom";
import Section from "../components/Section";
import Header from "../components/Header";
import {
  BackgroundCircles,
  BottomLine,
  Gradient,
} from "../components/design/Hero";
import { heroBackground } from "../assets";
import Button from "../components/Button";
import { scanner, scan_myself_And_other } from "../constants";

const RepositoryScanner = () => {
  const navigate = useNavigate();
  const [githubUrl, setGithubUrl] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [connectingLoading, setConnectingLoading] = useState(false);
  const [scanningLoading, setScanningLoading] = useState(false);

  const handleScanMyself = (e) => {
    console.log("handleScanMyself called");
    e.preventDefault();
    e.stopPropagation();
    setConnectingLoading(true);
    const CLIENT_ID = import.meta.env.VITE_GITHUB_CLIENT_ID;
    
    // Dynamic redirect URI based on current location
    const currentOrigin = window.location.origin;
    const REDIRECT_URI = `${currentOrigin}/auth/callback`;

    if (!CLIENT_ID) {
      setConnectingLoading(false);
      console.error("Missing VITE_GITHUB_CLIENT_ID");
      alert("GitHub client id is not configured. Check your frontend .env.");
      return;
    }

    console.log("GitHub OAuth Config:", {
      CLIENT_ID,
      REDIRECT_URI,
      currentOrigin
    });

    const encodedRedirect = encodeURIComponent(REDIRECT_URI);
    const scope = encodeURIComponent("read:user,repo");
    const state = "scan_self"; // Add state parameter for self-scan

    const oauthUrl = `https://github.com/login/oauth/authorize?client_id=${CLIENT_ID}&redirect_uri=${encodedRedirect}&scope=${scope}&state=${state}`;
    console.log("Redirecting to GitHub OAuth:", oauthUrl);

    window.location.href = oauthUrl;
  };

  const handleScanOthers = (e) => {
    console.log("handleScanOthers called");
    e.preventDefault();
    e.stopPropagation();
    
    if (!githubUrl.trim()) {
      alert("Please enter a GitHub URL or username");
      return;
    }

    setScanningLoading(true);

    // Extract username from GitHub URL or use as-is if it's just a username
    let username = githubUrl.trim();
    
    // Handle GitHub URLs
    if (username.includes('github.com/')) {
      const match = username.match(/github\.com\/([^\/]+)/);
      if (match) {
        username = match[1];
      } else {
        alert("Invalid GitHub URL format");
        setScanningLoading(false);
        return;
      }
    }

    // Remove @ symbol if present
    username = username.replace('@', '');

    // Validate username format (basic validation)
    if (!/^[a-zA-Z0-9]([a-zA-Z0-9-])*[a-zA-Z0-9]$/.test(username) && username.length > 1) {
      if (!/^[a-zA-Z0-9]$/.test(username)) {
        alert("Invalid GitHub username format");
        setScanningLoading(false);
        return;
      }
    }

    console.log("Scanning user:", username);

    // Navigate directly to scanning page for public repositories
    navigate("/scanning", {
      state: {
        scanType: "other",
        username: username,
        githubUrl: `https://github.com/${username}`,
        accessToken: null // No token needed for public repos
      },
      replace: true
    });
  };

  return (
    <div className="pt-[4.75rem] lg:pt-[5.25rem] overflow-hidden">
      <Header />

      <Section
        className="pt-[12rem] -mt-[5.25rem] pb-20"
        crosses
        crossesOffset="lg:translate-y-[5.25rem]"
        customPaddings
        id="scanner"
      >
        <div className="container relative">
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

          <div className="relative z-1 max-w-[62rem] mx-auto text-center mb-[3.875rem] md:mb-20 lg:mb-[6.25rem]">
            <h1 className="h1 mb-6 text-n-1">Level Up Your Career</h1>
            <p className="body-1 max-w-3xl mx-auto mb-12 text-n-2 lg:mb-16">
              Scan your repositories or analyze any GitHub profile.
            </p>

            {/* Scanning Options */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-4xl mx-auto">
              {scan_myself_And_other.map((item) => (
                <div
                  key={item.id}
                  className="relative p-0.5 bg-conic-gradient rounded-2xl"
                >
                  <div className="relative bg-n-8 rounded-[1rem] p-8 h-full">
                    <div className="flex flex-col items-center text-center h-full">
                      {/* 1. Dynamic Icon Container */}
                      <div className="w-16 h-16 bg-n-7 rounded-full flex items-center justify-center mb-6">
                        <img
                          src={item.icon}
                          width={32}
                          height={32}
                          alt={item.title || ""}
                          className="object-contain"
                        />
                      </div>

                      {/* 2. Dynamic Text */}
                      <h3 className="h4 mb-4 text-n-1">{item.title}</h3>
                      <p
                        className={`body-2 text-n-3 mb-6 ${
                          item.id === "0" ? "flex-grow" : ""
                        }`}
                      >
                        {item.description}
                      </p>

                      {/* 3. Conditional Input field (Only for Scan Others) */}
                      {item.id === "1" && (
                        <div className="w-full mb-4">
                          <input
                            type="text"
                            value={githubUrl}
                            onChange={(e) => setGithubUrl(e.target.value)}
                            onKeyDown={(e) => {
                              if (e.key === 'Enter') {
                                e.preventDefault();
                                handleScanOthers(e);
                              }
                            }}
                            placeholder="Enter GitHub URL or username"
                            className="w-full px-4 py-3 bg-n-7 border border-n-6 rounded-lg text-n-1 placeholder-n-4 focus:border-color-1 focus:outline-none"
                          />
                        </div>
                      )}

                      {/* 4. Dynamic Button Action */}
                      <Button
                        onClick={(e) => {
                          e.preventDefault();
                          e.stopPropagation();
                          if (item.id === "0") {
                            handleScanMyself(e);
                          } else {
                            handleScanOthers(e);
                          }
                        }}
                        disabled={item.id === "0" ? connectingLoading : scanningLoading}
                        className="w-full"
                        white
                      >
                        {item.id === "0"
                          ? connectingLoading
                            ? "Connecting..."
                            : item.buttonText
                          : scanningLoading
                          ? "Scanning..."
                          : item.buttonText}
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-20 lg:gap-32 mt-24 max-w-6xl mx-auto px-4">
              {scanner.map((item) => (
                <div
                  key={item.id}
                  className="text-center flex flex-col items-center"
                >
                  {/* Icon Container */}
                  <div className="w-20 h-20 bg-n-7 rounded-full flex items-center justify-center mb-8 border border-n-1/10 shadow-2xl">
                    <img
                      src={item.icon}
                      width={40}
                      height={40}
                      alt={item.title}
                      className="object-contain"
                    />
                  </div>

                  {/* Content */}
                  <h4 className="h5 mb-4 text-n-1 font-bold">{item.title}</h4>
                  <p className="body-2 text-n-3 max-w-[280px]">{item.text}</p>
                </div>
              ))}
            </div>

            <Gradient />
          </div>
        </div>
        <BottomLine />
      </Section>
    </div>
  );
};

export default RepositoryScanner;
