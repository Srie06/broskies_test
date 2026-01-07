import React from 'react';
import { useNavigate } from 'react-router-dom';
import ResumeSlider from '../components/ResumeSlider';
import Section from '../components/Section';
import { ArrowLeft, Github, Code, Trophy, Star } from 'lucide-react';

const ResumeDemo = () => {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-n-8 overflow-hidden">
      {/* Background decorative elements */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-0 left-0 w-full h-full bg-gradient-to-br from-color-1/5 via-transparent to-color-4/5 opacity-30" />
        <div className="absolute top-1/3 right-1/4 w-32 h-32 bg-gradient-to-r from-color-2/20 to-color-3/20 rounded-full blur-xl animate-pulse" />
        <div className="absolute bottom-1/3 left-1/4 w-24 h-24 bg-gradient-to-r from-color-5/20 to-color-6/20 rounded-full blur-xl animate-pulse delay-1000" />
      </div>

      <Section className="pt-[8rem] pb-[4rem]" customPaddings>
        <div className="container relative z-10">
          {/* Header */}
          <div className="text-center mb-12">
            <button
              onClick={() => navigate('/')}
              className="inline-flex items-center gap-2 mb-6 px-4 py-2 bg-n-7/50 hover:bg-n-7 text-n-1 rounded-lg transition-all duration-200 backdrop-blur-sm border border-n-6/50"
            >
              <ArrowLeft className="w-4 h-4" />
              Back to Home
            </button>
            
            <h1 className="text-4xl lg:text-5xl font-bold text-n-1 mb-4">
              Resume <span className="text-color-1">Transformation</span> Demo
            </h1>
            <p className="text-lg text-n-3 max-w-3xl mx-auto mb-8">
              See how BroskiesHub transforms traditional resumes into comprehensive, 
              data-driven developer profiles with real GitHub analysis and rankings.
            </p>
            
            {/* Feature badges */}
            <div className="flex flex-wrap justify-center gap-3 mb-8">
              <div className="flex items-center gap-2 px-3 py-1 bg-color-1/20 text-color-1 rounded-full text-sm border border-color-1/30">
                <Code className="w-4 h-4" />
                V3 Code Analysis
              </div>
              <div className="flex items-center gap-2 px-3 py-1 bg-color-2/20 text-color-2 rounded-full text-sm border border-color-2/30">
                <Github className="w-4 h-4" />
                GitHub Integration
              </div>
              <div className="flex items-center gap-2 px-3 py-1 bg-color-3/20 text-color-3 rounded-full text-sm border border-color-3/30">
                <Trophy className="w-4 h-4" />
                Real Rankings
              </div>
              <div className="flex items-center gap-2 px-3 py-1 bg-color-4/20 text-color-4 rounded-full text-sm border border-color-4/30">
                <Star className="w-4 h-4" />
                Authenticity Score
              </div>
            </div>
          </div>

          {/* Resume Slider */}
          <div className="flex justify-center mb-12">
            <ResumeSlider />
          </div>

          {/* Feature Comparison */}
          <div className="max-w-4xl mx-auto">
            <h2 className="text-2xl font-bold text-n-1 text-center mb-8">
              Why BroskiesHub Analysis Matters
            </h2>
            
            <div className="grid md:grid-cols-2 gap-8">
              {/* Traditional Resume Limitations */}
              <div className="bg-n-7/50 backdrop-blur-sm rounded-xl p-6 border border-n-6/50">
                <h3 className="text-xl font-semibold text-n-1 mb-4 flex items-center gap-2">
                  <div className="w-3 h-3 bg-red-500 rounded-full"></div>
                  Traditional Resume
                </h3>
                <ul className="space-y-3 text-n-3">
                  <li className="flex items-start gap-2">
                    <span className="text-red-500 mt-1">✗</span>
                    <span>Static information with no verification</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-red-500 mt-1">✗</span>
                    <span>No insight into actual coding ability</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-red-500 mt-1">✗</span>
                    <span>Easy to exaggerate or fabricate skills</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-red-500 mt-1">✗</span>
                    <span>No competitive context or rankings</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-red-500 mt-1">✗</span>
                    <span>Limited to self-reported achievements</span>
                  </li>
                </ul>
              </div>

              {/* BroskiesHub Advantages */}
              <div className="bg-gradient-to-br from-color-1/10 to-color-2/10 backdrop-blur-sm rounded-xl p-6 border border-color-1/30">
                <h3 className="text-xl font-semibold text-n-1 mb-4 flex items-center gap-2">
                  <div className="w-3 h-3 bg-color-1 rounded-full"></div>
                  BroskiesHub Analysis
                </h3>
                <ul className="space-y-3 text-n-3">
                  <li className="flex items-start gap-2">
                    <span className="text-color-1 mt-1">✓</span>
                    <span>V3 repository analysis with 91.9% success rate</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-color-1 mt-1">✓</span>
                    <span>AST-based complexity analysis and code quality metrics</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-color-1 mt-1">✓</span>
                    <span>Bot detection and authenticity verification</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-color-1 mt-1">✓</span>
                    <span>Real-time rankings: Global, University, District</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-color-1 mt-1">✓</span>
                    <span>Comprehensive GitHub activity and timing analysis</span>
                  </li>
                </ul>
              </div>
            </div>
          </div>

          {/* Technical Specifications */}
          <div className="max-w-4xl mx-auto mt-12">
            <h2 className="text-2xl font-bold text-n-1 text-center mb-8">
              Technical Specifications
            </h2>
            
            <div className="grid md:grid-cols-3 gap-6">
              <div className="bg-n-7/50 backdrop-blur-sm rounded-xl p-6 border border-n-6/50 text-center">
                <div className="w-12 h-12 bg-color-1/20 rounded-lg flex items-center justify-center mx-auto mb-4">
                  <Code className="w-6 h-6 text-color-1" />
                </div>
                <h3 className="text-lg font-semibold text-n-1 mb-2">Code Analysis</h3>
                <ul className="text-sm text-n-3 space-y-1">
                  <li>60+ file extensions</li>
                  <li>AST-based Python analysis</li>
                  <li>JavaScript pattern matching</li>
                  <li>Cyclomatic complexity</li>
                  <li>Halstead metrics</li>
                </ul>
              </div>

              <div className="bg-n-7/50 backdrop-blur-sm rounded-xl p-6 border border-n-6/50 text-center">
                <div className="w-12 h-12 bg-color-2/20 rounded-lg flex items-center justify-center mx-auto mb-4">
                  <Github className="w-6 h-6 text-color-2" />
                </div>
                <h3 className="text-lg font-semibold text-n-1 mb-2">GitHub Integration</h3>
                <ul className="text-sm text-n-3 space-y-1">
                  <li>GraphQL + REST API</li>
                  <li>10-directory deep scan</li>
                  <li>Commit timing analysis</li>
                  <li>Statistical bot detection</li>
                  <li>Activity heatmaps</li>
                </ul>
              </div>

              <div className="bg-n-7/50 backdrop-blur-sm rounded-xl p-6 border border-n-6/50 text-center">
                <div className="w-12 h-12 bg-color-3/20 rounded-lg flex items-center justify-center mx-auto mb-4">
                  <Trophy className="w-6 h-6 text-color-3" />
                </div>
                <h3 className="text-lg font-semibold text-n-1 mb-2">Scoring System</h3>
                <ul className="text-sm text-n-3 space-y-1">
                  <li>Quality Score (40%)</li>
                  <li>Activity Score (35%)</li>
                  <li>Authenticity Score (25%)</li>
                  <li>C.O.D.E methodology</li>
                  <li>Real-time rankings</li>
                </ul>
              </div>
            </div>
          </div>

          {/* Call to Action */}
          <div className="text-center mt-12">
            <div className="bg-gradient-to-r from-color-1/20 to-color-2/20 backdrop-blur-sm rounded-xl p-8 border border-color-1/30 max-w-2xl mx-auto">
              <h3 className="text-2xl font-bold text-n-1 mb-4">
                Ready to Transform Your Profile?
              </h3>
              <p className="text-n-3 mb-6">
                Join thousands of developers who have discovered their true potential with BroskiesHub's comprehensive analysis.
              </p>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <button
                  onClick={() => navigate('/scan')}
                  className="px-6 py-3 bg-gradient-to-r from-color-1 to-color-2 text-white font-medium rounded-lg hover:from-color-1/80 hover:to-color-2/80 transition-all duration-200 shadow-lg"
                >
                  Scan Your Repositories
                </button>
                <button
                  onClick={() => navigate('/dashboard')}
                  className="px-6 py-3 bg-n-7/50 hover:bg-n-7 text-n-1 font-medium rounded-lg transition-all duration-200 backdrop-blur-sm border border-n-6/50"
                >
                  View Dashboard
                </button>
              </div>
            </div>
          </div>
        </div>
      </Section>
    </div>
  );
};

export default ResumeDemo;