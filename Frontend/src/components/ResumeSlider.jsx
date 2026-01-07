import React, { useState, useRef, useEffect } from 'react';

// Icons for the resume
const GithubIcon = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
    <path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22"></path>
  </svg>
);

const CodeIcon = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
    <polyline points="16 18 22 12 16 6"></polyline>
    <polyline points="8 6 2 12 8 18"></polyline>
  </svg>
);

const VerifiedIcon = () => (
  <svg width="12" height="12" viewBox="0 0 24 24" fill="#38bdf8" stroke="none">
    <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"></path>
  </svg>
);

const TrophyIcon = () => (
  <svg width="12" height="12" viewBox="0 0 24 24" fill="#fbbf24" stroke="none">
    <path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6m0 5a2.5 2.5 0 0 1 2.5-2.5M6 9H4.5a2.5 2.5 0 0 1 0-5H6m0 5a2.5 2.5 0 0 1 2.5-2.5m0 0V3.5a2.5 2.5 0 0 1 5 0V6.5h.5a2.5 2.5 0 0 1 0 5h-.5a2.5 2.5 0 0 1-2.5-2.5m0 0h3m-3 0h3m-3 0v4a2.5 2.5 0 0 1-5 0v-4m0 0h3"></path>
  </svg>
);

const ResumeSlider = ({ className = "" }) => {
  // Initialize slider to exact center (50%)
  const [sliderPosition, setSliderPosition] = useState(50);
  const containerRef = useRef(null);
  const isDragging = useRef(false);

  // Ensure slider starts at center on component mount
  useEffect(() => {
    setSliderPosition(50);
  }, []);

  // Fast, responsive slider movement
  const handleMove = (clientX) => {
    if (containerRef.current) {
      const rect = containerRef.current.getBoundingClientRect();
      const x = clientX - rect.left;
      const percentage = Math.min(Math.max((x / rect.width) * 100, 0), 100);
      setSliderPosition(percentage);
    }
  };

  const onMouseDown = (e) => {
    e.preventDefault();
    isDragging.current = true;
    handleMove(e.clientX);
  };

  const onTouchStart = (e) => {
    e.preventDefault();
    isDragging.current = true;
    handleMove(e.touches[0].clientX);
  };

  // Global event listeners for smooth dragging
  useEffect(() => {
    const handleGlobalMove = (e) => {
      if (isDragging.current) {
        e.preventDefault();
        handleMove(e.clientX);
      }
    };

    const handleGlobalTouchMove = (e) => {
      if (isDragging.current) {
        e.preventDefault();
        handleMove(e.touches[0].clientX);
      }
    };

    const handleGlobalUp = () => {
      isDragging.current = false;
    };

    document.addEventListener('mousemove', handleGlobalMove);
    document.addEventListener('touchmove', handleGlobalTouchMove, { passive: false });
    document.addEventListener('mouseup', handleGlobalUp);
    document.addEventListener('touchend', handleGlobalUp);

    return () => {
      document.removeEventListener('mousemove', handleGlobalMove);
      document.removeEventListener('touchmove', handleGlobalTouchMove);
      document.removeEventListener('mouseup', handleGlobalUp);
      document.removeEventListener('touchend', handleGlobalUp);
    };
  }, []);

  return (
    <div className={`${className} flex flex-col items-center`}>
      {/* Instruction */}
      <div className="mb-2 text-center">
        <p className="text-xs text-n-2 font-medium">
          Drag to see the <span className="text-color-1 font-semibold">Real Value</span>
        </p>
      </div>
      
      {/* Resume Container - Full size to eliminate gaps */}
      <div 
        ref={containerRef}
        className="relative bg-white shadow-2xl overflow-hidden cursor-ew-resize select-none border border-gray-200 rounded-lg"
        style={{ 
          width: '12cm',   // Increased to fill better
          height: '14cm',  // Increased to show all content
          aspectRatio: '12/14'
        }}
        onMouseDown={onMouseDown}
        onTouchStart={onTouchStart}
      >
        {/* Traditional Resume Layer (Base) */}
        <div className="absolute inset-0 bg-white text-black font-serif overflow-hidden">
          <div className="p-3 h-full text-xs leading-tight flex flex-col">
            {/* Header */}
            <header className="border-b border-black pb-1 mb-2 flex-shrink-0">
              <h1 className="text-base font-bold uppercase mb-0.5">RAHUL SHARMA</h1>
              <p className="text-xs">CSE Student | Chennai | rahul@email.com</p>
            </header>
            
            {/* Content in two columns */}
            <div className="grid grid-cols-2 gap-3 flex-1 overflow-hidden">
              
              {/* Left Column */}
              <div className="space-y-2">
                {/* Education */}
                <section>
                  <h3 className="text-xs font-bold uppercase border-b border-gray-400 pb-0.5 mb-1">EDUCATION</h3>
                  <div>
                    <p className="font-semibold text-xs">B.E. Computer Science</p>
                    <p className="text-xs">Anna University (2021-2025)</p>
                    <p className="text-xs">CGPA: 8.5/10</p>
                  </div>
                </section>
                
                {/* Experience */}
                <section>
                  <h3 className="text-xs font-bold uppercase border-b border-gray-400 pb-0.5 mb-1">EXPERIENCE</h3>
                  <div>
                    <div className="flex justify-between text-xs">
                      <strong>Python Developer Intern</strong>
                      <span>Jun-Aug 2024</span>
                    </div>
                    <p className="italic text-xs">StartUp Inc., Chennai</p>
                    <ul className="list-disc pl-2 text-xs mt-0.5 space-y-0">
                      <li>Backend API development</li>
                      <li>Database optimization</li>
                      <li>Team collaboration</li>
                    </ul>
                  </div>
                </section>
                
                {/* Skills */}
                <section>
                  <h3 className="text-xs font-bold uppercase border-b border-gray-400 pb-0.5 mb-1">SKILLS</h3>
                  <p className="text-xs">Python, Java, HTML, CSS, JavaScript, SQL, Problem Solving</p>
                </section>
              </div>

              {/* Right Column */}
              <div className="space-y-2">
                {/* Projects */}
                <section>
                  <h3 className="text-xs font-bold uppercase border-b border-gray-400 pb-0.5 mb-1">PROJECTS</h3>
                  <div className="space-y-1">
                    <div>
                      <p className="font-semibold text-xs">Library Management System</p>
                      <p className="text-xs">Python, SQL - Book records management</p>
                    </div>
                    <div>
                      <p className="font-semibold text-xs">E-commerce Website</p>
                      <p className="text-xs">HTML, CSS, JS - Shopping cart functionality</p>
                    </div>
                    <div>
                      <p className="font-semibold text-xs">Portfolio Website</p>
                      <p className="text-xs">React, Node.js - Personal showcase</p>
                    </div>
                  </div>
                </section>
                
                {/* Achievements */}
                <section>
                  <h3 className="text-xs font-bold uppercase border-b border-gray-400 pb-0.5 mb-1">ACHIEVEMENTS</h3>
                  <ul className="text-xs space-y-0.5">
                    <li>• Dean's List for Academic Excellence</li>
                    <li>• Winner - College Coding Competition</li>
                    <li>• Tech Community Volunteer</li>
                    <li>• Published Research Paper</li>
                    <li>• Internship Certificate of Excellence</li>
                  </ul>
                </section>

                {/* Certifications */}
                <section>
                  <h3 className="text-xs font-bold uppercase border-b border-gray-400 pb-0.5 mb-1">CERTIFICATIONS</h3>
                  <ul className="text-xs space-y-0.5">
                    <li>• AWS Cloud Practitioner</li>
                    <li>• Python Programming Certificate</li>
                    <li>• Full Stack Development</li>
                  </ul>
                </section>
              </div>
            </div>
          </div>
        </div>

        {/* Modern BroskiesHub Analysis Layer (Overlay) */}
        <div 
          className="absolute inset-0 bg-slate-900 text-slate-100 overflow-hidden border-r-2 border-cyan-400 transition-none"
          style={{ width: `${sliderPosition}%` }}
        >
          <div className="w-full h-full" style={{ minWidth: '12cm' }}>
            <div className="p-2 h-full text-xs overflow-hidden flex flex-col">
              {/* Modern Header */}
              <div className="flex justify-between items-start mb-2 border-b border-slate-600 pb-2 flex-shrink-0">
                <div>
                  <h1 className="text-xl font-bold font-sans flex items-center gap-2 mb-1">
                    RAHUL SHARMA <VerifiedIcon/>
                  </h1>
                  <p className="text-slate-300 text-xs">Full Stack Engineer | Top 5% GitHub Contributor</p>
                  <div className="flex items-center gap-2 mt-1">
                    <TrophyIcon />
                    <span className="text-xs text-yellow-400">Global Rank #1,247</span>
                  </div>
                </div>
                <div className="text-center border border-cyan-400 rounded-lg p-2 bg-cyan-400/10">
                  <span className="text-xs block text-cyan-300">C.O.D.E</span>
                  <strong className="text-lg text-cyan-400">92/100</strong>
                </div>
              </div>

              {/* Content Grid - Two columns for better space usage */}
              <div className="grid grid-cols-2 gap-2 flex-1 overflow-hidden">
                
                {/* Left Column */}
                <div className="space-y-2">
                  {/* V3 Analysis Results */}
                  <div>
                    <h3 className="text-cyan-400 text-xs uppercase tracking-wide mb-1 flex items-center gap-1">
                      <CodeIcon /> V3 ANALYSIS
                    </h3>
                    <div className="bg-slate-800 rounded p-2 border border-slate-600">
                      <div className="grid grid-cols-3 gap-1 mb-2">
                        <div className="text-center">
                          <div className="text-sm font-bold text-white">15</div>
                          <div className="text-xs text-slate-400">Repos</div>
                        </div>
                        <div className="text-center">
                          <div className="text-sm font-bold text-green-400">91.9%</div>
                          <div className="text-xs text-slate-400">Success</div>
                        </div>
                        <div className="text-center">
                          <div className="text-sm font-bold text-cyan-400">171</div>
                          <div className="text-xs text-slate-400">Files</div>
                        </div>
                      </div>
                      
                      {/* Language Distribution */}
                      <div className="mb-2">
                        <div className="text-xs text-slate-300 mb-1">Languages:</div>
                        <div className="flex gap-1 flex-wrap">
                          <div className="bg-blue-600 px-1 py-0.5 rounded text-xs">Python 45%</div>
                          <div className="bg-yellow-600 px-1 py-0.5 rounded text-xs">JS 30%</div>
                          <div className="bg-green-600 px-1 py-0.5 rounded text-xs">Java 15%</div>
                          <div className="bg-red-600 px-1 py-0.5 rounded text-xs">C++ 10%</div>
                        </div>
                      </div>

                      {/* Additional Metrics */}
                      <div className="grid grid-cols-2 gap-1">
                        <div>
                          <div className="text-xs text-slate-400">Total Lines</div>
                          <div className="text-xs text-white font-bold">25,847</div>
                        </div>
                        <div>
                          <div className="text-xs text-slate-400">Test Coverage</div>
                          <div className="text-xs text-green-400 font-bold">87%</div>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Complexity Analysis */}
                  <div>
                    <h3 className="text-cyan-400 text-xs uppercase tracking-wide mb-1">COMPLEXITY</h3>
                    <div className="bg-slate-800 rounded p-2 border border-slate-600">
                      <div className="grid grid-cols-2 gap-2 mb-2">
                        <div>
                          <div className="text-xs text-slate-400 mb-1">AST Analysis</div>
                          <div className="text-xs text-white">Functions: 127</div>
                          <div className="text-xs text-white">Classes: 23</div>
                          <div className="text-xs text-white">Modules: 8</div>
                        </div>
                        <div>
                          <div className="text-xs text-slate-400 mb-1">Quality</div>
                          <div className="text-xs text-white">15k+ Lines</div>
                          <div className="text-xs text-green-400">98% Clean</div>
                          <div className="text-xs text-blue-400">A+ Grade</div>
                        </div>
                      </div>
                      
                      {/* Complexity Metrics */}
                      <div className="grid grid-cols-3 gap-1">
                        <div className="text-center">
                          <div className="text-xs text-slate-400">Cyclomatic</div>
                          <div className="text-xs text-green-400 font-bold">2.3</div>
                        </div>
                        <div className="text-center">
                          <div className="text-xs text-slate-400">Maintainability</div>
                          <div className="text-xs text-green-400 font-bold">85</div>
                        </div>
                        <div className="text-center">
                          <div className="text-xs text-slate-400">Debt Ratio</div>
                          <div className="text-xs text-green-400 font-bold">0.2%</div>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Security Analysis - NEW */}
                  <div>
                    <h3 className="text-cyan-400 text-xs uppercase tracking-wide mb-1">SECURITY</h3>
                    <div className="bg-slate-800 rounded p-2 border border-slate-600">
                      <div className="grid grid-cols-2 gap-2 mb-2">
                        <div>
                          <div className="text-xs text-slate-400 mb-1">Vulnerabilities</div>
                          <div className="text-xs text-green-400 font-bold">0 Critical</div>
                          <div className="text-xs text-yellow-400">2 Medium</div>
                          <div className="text-xs text-blue-400">5 Low</div>
                        </div>
                        <div>
                          <div className="text-xs text-slate-400 mb-1">Security Score</div>
                          <div className="text-sm font-bold text-green-400">94/100</div>
                          <div className="text-xs text-green-400">Excellent</div>
                        </div>
                      </div>
                      
                      <div className="grid grid-cols-2 gap-2 mb-2">
                        <div>
                          <div className="text-xs text-slate-400">Dependencies</div>
                          <div className="text-xs text-green-400">✓ Up to date</div>
                        </div>
                        <div>
                          <div className="text-xs text-slate-400">Secrets</div>
                          <div className="text-xs text-green-400">✓ No leaks</div>
                        </div>
                      </div>
                      
                      <div className="grid grid-cols-2 gap-2">
                        <div>
                          <div className="text-xs text-slate-400">SAST Scan</div>
                          <div className="text-xs text-green-400">✓ Passed</div>
                        </div>
                        <div>
                          <div className="text-xs text-slate-400">License</div>
                          <div className="text-xs text-blue-400">MIT</div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Right Column */}
                <div className="space-y-2">
                  {/* GitHub Activity */}
                  <div>
                    <h3 className="text-cyan-400 text-xs uppercase tracking-wide mb-1 flex items-center gap-1">
                      <GithubIcon /> ACTIVITY
                    </h3>
                    <div className="bg-slate-800 rounded p-2 border border-slate-600">
                      <div className="grid grid-cols-2 gap-2 mb-2">
                        <div>
                          <div className="text-xs text-slate-400">Commits</div>
                          <div className="text-xs text-white font-bold">450/year</div>
                        </div>
                        <div>
                          <div className="text-xs text-slate-400">PRs</div>
                          <div className="text-xs text-white font-bold">42 merged</div>
                        </div>
                      </div>
                      
                      <div className="grid grid-cols-2 gap-2 mb-2">
                        <div>
                          <div className="text-xs text-slate-400">Issues</div>
                          <div className="text-xs text-white">18 resolved</div>
                        </div>
                        <div>
                          <div className="text-xs text-slate-400">Reviews</div>
                          <div className="text-xs text-white">67 given</div>
                        </div>
                      </div>
                      
                      {/* Activity Heatmap */}
                      <div className="flex items-center gap-1 mb-1">
                        <span className="text-xs text-slate-400">Activity:</span>
                        <div className="flex gap-0.5">
                          {[...Array(12)].map((_, i) => (
                            <div 
                              key={i} 
                              className={`w-1 h-1 rounded-sm ${
                                i % 3 === 0 ? 'bg-green-600' : i % 2 === 0 ? 'bg-green-500' : 'bg-slate-700'
                              }`}
                            />
                          ))}
                        </div>
                      </div>
                      
                      <div className="text-xs text-slate-400">
                        Streak: <span className="text-green-400 font-bold">23 days</span>
                      </div>
                    </div>
                  </div>

                  {/* Rankings */}
                  <div>
                    <h3 className="text-cyan-400 text-xs uppercase tracking-wide mb-1">RANKINGS</h3>
                    <div className="bg-slate-800 rounded p-2 border border-slate-600">
                      <div className="grid grid-cols-2 gap-2 mb-2">
                        <div>
                          <div className="text-xs text-slate-400 mb-0.5">Authenticity</div>
                          <div className="text-sm font-bold text-green-400">85/100</div>
                        </div>
                        <div>
                          <div className="text-xs text-slate-400 mb-0.5">District</div>
                          <div className="text-sm font-bold text-yellow-400">#12</div>
                        </div>
                      </div>
                      <div className="grid grid-cols-2 gap-2 mb-2">
                        <div>
                          <div className="text-xs text-slate-400 mb-0.5">State</div>
                          <div className="text-sm font-bold text-blue-400">#45</div>
                        </div>
                        <div>
                          <div className="text-xs text-slate-400 mb-0.5">National</div>
                          <div className="text-sm font-bold text-purple-400">#1,247</div>
                        </div>
                      </div>
                      
                      {/* Percentile */}
                      <div className="text-center border-t border-slate-600 pt-1">
                        <div className="text-xs text-slate-400">Top Percentile</div>
                        <div className="text-lg font-bold text-cyan-400">5%</div>
                      </div>
                    </div>
                  </div>

                  {/* Skills & Technologies - NEW */}
                  <div>
                    <h3 className="text-cyan-400 text-xs uppercase tracking-wide mb-1">TECH STACK</h3>
                    <div className="bg-slate-800 rounded p-2 border border-slate-600">
                      <div className="mb-2">
                        <div className="text-xs text-slate-400 mb-1">Frontend</div>
                        <div className="flex gap-1 flex-wrap">
                          <span className="bg-blue-600 px-1 py-0.5 rounded text-xs">React</span>
                          <span className="bg-green-600 px-1 py-0.5 rounded text-xs">Vue.js</span>
                          <span className="bg-orange-600 px-1 py-0.5 rounded text-xs">HTML5</span>
                        </div>
                      </div>
                      
                      <div className="mb-2">
                        <div className="text-xs text-slate-400 mb-1">Backend</div>
                        <div className="flex gap-1 flex-wrap">
                          <span className="bg-green-600 px-1 py-0.5 rounded text-xs">Node.js</span>
                          <span className="bg-blue-600 px-1 py-0.5 rounded text-xs">Django</span>
                          <span className="bg-red-600 px-1 py-0.5 rounded text-xs">Flask</span>
                        </div>
                      </div>
                      
                      <div>
                        <div className="text-xs text-slate-400 mb-1">Database</div>
                        <div className="flex gap-1 flex-wrap">
                          <span className="bg-blue-600 px-1 py-0.5 rounded text-xs">PostgreSQL</span>
                          <span className="bg-green-600 px-1 py-0.5 rounded text-xs">MongoDB</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Achievements */}
                  <div>
                    <h3 className="text-cyan-400 text-xs uppercase tracking-wide mb-1">ACHIEVEMENTS</h3>
                    <div className="bg-slate-800 rounded p-2 border border-slate-600">
                      <ul className="text-xs space-y-1">
                        <li className="flex items-center gap-1">
                          <TrophyIcon />
                          <span className="text-slate-300">Top 5% Contributor</span>
                        </li>
                        <li className="flex items-center gap-1">
                          <VerifiedIcon />
                          <span className="text-slate-300">Verified Profile</span>
                        </li>
                        <li className="flex items-center gap-1">
                          <CodeIcon />
                          <span className="text-slate-300">15+ Projects</span>
                        </li>
                        <li className="flex items-center gap-1">
                          <GithubIcon />
                          <span className="text-slate-300">Open Source Contributor</span>
                        </li>
                        <li className="flex items-center gap-1">
                          <TrophyIcon />
                          <span className="text-slate-300">Hackathon Winner</span>
                        </li>
                      </ul>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Slider Handle */}
        <div 
          className="absolute top-0 bottom-0 w-8 -ml-4 z-30 cursor-ew-resize flex justify-center items-center"
          style={{ left: `${sliderPosition}%` }}
        >
          {/* Center line indicator when at 50% */}
          {Math.abs(sliderPosition - 50) < 2 && (
            <div className="absolute top-0 bottom-0 w-0.5 bg-yellow-400 shadow-lg shadow-yellow-400/50 animate-pulse"></div>
          )}
          <div className="absolute top-0 bottom-0 w-0.5 bg-cyan-400 shadow-lg shadow-cyan-400/50"></div>
          <div className={`w-8 h-8 rounded-full flex justify-center items-center shadow-xl border border-white transition-colors duration-200 ${
            Math.abs(sliderPosition - 50) < 2 ? 'bg-yellow-400 shadow-yellow-400/50' : 'bg-cyan-400 shadow-cyan-400/50'
          }`}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2">
              <path d="M18 8L22 12L18 16"/>
              <path d="M6 8L2 12L6 16"/>
            </svg>
          </div>
        </div>

        {/* Progress indicator - positioned near percentile area */}
        <div className="absolute bottom-12 left-1/2 transform -translate-x-1/2 bg-black/70 text-white px-2 py-0.5 rounded-full text-xs">
          {Math.abs(sliderPosition - 50) < 2 ? 'Perfect Balance' : sliderPosition < 50 ? 'Traditional' : 'BroskiesHub'}
        </div>
      </div>
    </div>
  );
};

export default ResumeSlider;