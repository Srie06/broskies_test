import { useState, useEffect, useRef } from "react";
import { motion } from "framer-motion";
import { Code, Database, Brain, Zap, TrendingUp, Star, AlertCircle, Loader2 } from "lucide-react";
import { useUser } from "../contexts/UserContext";
import languageService from "../services/languageService";

// Language Card Component
const LanguageCard = ({ language, index }) => {
  const [animatedPercentage, setAnimatedPercentage] = useState(0);
  
  useEffect(() => {
    const timer = setTimeout(() => {
      setAnimatedPercentage(language.percentage);
    }, 300 + (index * 100));
    return () => clearTimeout(timer);
  }, [language.percentage, index]);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: index * 0.1 }}
      className="group relative p-6 rounded-xl backdrop-blur-xl bg-white/10 dark:bg-white/5 border border-white/20 dark:border-white/10 hover:bg-white/20 dark:hover:bg-white/10 transition-all duration-300 hover:shadow-2xl hover:scale-105"
      style={{
        boxShadow: '0 8px 32px 0 rgba(0, 0, 0, 0.1)',
      }}
    >
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div 
            className="w-4 h-4 rounded-full shadow-lg" 
            style={{ 
              backgroundColor: language.color,
              boxShadow: `0 0 10px ${language.color}80`
            }}
          />
          <h3 className="text-gray-900 dark:text-white font-semibold">{language.name}</h3>
        </div>
        <span className="text-gray-700 dark:text-gray-300 font-mono text-lg font-bold">
          {animatedPercentage.toFixed(1)}%
        </span>
      </div>
      
      <div className="w-full bg-white/20 dark:bg-black/20 rounded-full h-3 overflow-hidden backdrop-blur-sm mb-4">
        <motion.div
          className="h-full rounded-full transition-all duration-1000 shadow-lg"
          style={{ 
            backgroundColor: language.color,
            boxShadow: `0 0 20px ${language.color}40`
          }}
          initial={{ width: 0 }}
          animate={{ width: `${animatedPercentage}%` }}
          transition={{ duration: 1, delay: 0.3 + (index * 0.1) }}
        />
      </div>
      
      <div className="grid grid-cols-2 gap-4 text-sm">
        <div>
          <div className="text-gray-500 dark:text-gray-400">Files</div>
          <div className="text-gray-900 dark:text-white font-semibold">{language.files || 0}</div>
        </div>
        <div>
          <div className="text-gray-500 dark:text-gray-400">Lines</div>
          <div className="text-gray-900 dark:text-white font-semibold">{(language.lines || 0).toLocaleString()}</div>
        </div>
      </div>
    </motion.div>
  );
};

// Tech Stack Visualization Component
const TechStackVisualization = ({ techStack }) => {
  const [selectedCategory, setSelectedCategory] = useState(null);

  // Transform tech stack data for visualization
  const techStackData = [
    {
      name: 'Frontend',
      value: techStack?.frontend?.length || 0,
      color: '#FF6B6B',
      children: techStack?.frontend || [],
    },
    {
      name: 'Backend',
      value: techStack?.backend?.length || 0,
      color: '#51CF66',
      children: techStack?.backend || [],
    },
    {
      name: 'Machine Learning',
      value: techStack?.ml?.length || 0,
      color: '#FFD43B',
      children: techStack?.ml || [],
    },
  ];

  return (
    <div className="relative p-8 rounded-2xl backdrop-blur-xl bg-white/10 dark:bg-white/5 border border-white/20 dark:border-white/10 shadow-2xl">
      <h3 className="text-2xl font-bold text-gray-900 dark:text-white mb-6 text-center">
        Technology Distribution
      </h3>
      
      {/* Simplified Tech Stack Visualization */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {techStackData.map((category, index) => (
          <motion.div
            key={category.name}
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.5, delay: index * 0.2 }}
            className={`p-6 rounded-xl backdrop-blur-sm border transition-all duration-300 cursor-pointer ${
              selectedCategory === category.name
                ? 'bg-white/30 dark:bg-white/20 border-white/40 dark:border-white/30 scale-105'
                : 'bg-white/10 dark:bg-white/5 border-white/20 dark:border-white/10 hover:bg-white/20 dark:hover:bg-white/10'
            }`}
            onClick={() => setSelectedCategory(selectedCategory === category.name ? null : category.name)}
          >
            <div className="flex items-center gap-3 mb-4">
              <div 
                className="w-6 h-6 rounded-full shadow-lg flex items-center justify-center"
                style={{ backgroundColor: category.color }}
              >
                {category.name === 'Frontend' && <Code className="w-4 h-4 text-white" />}
                {category.name === 'Backend' && <Database className="w-4 h-4 text-white" />}
                {category.name === 'Machine Learning' && <Brain className="w-4 h-4 text-white" />}
              </div>
              <h4 className="text-lg font-semibold text-gray-900 dark:text-white">
                {category.name}
              </h4>
            </div>
            
            <div className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
              {category.value}
            </div>
            <div className="text-gray-600 dark:text-gray-400 text-sm mb-4">
              Technologies
            </div>
            
            {selectedCategory === category.name && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                exit={{ opacity: 0, height: 0 }}
                className="space-y-2"
              >
                {category.children.map((tech, techIndex) => (
                  <div key={tech.name} className="flex items-center gap-2">
                    <div 
                      className="w-3 h-3 rounded-full"
                      style={{ backgroundColor: tech.color }}
                    />
                    <span className="text-gray-700 dark:text-gray-300 text-sm">
                      {tech.name}
                    </span>
                  </div>
                ))}
              </motion.div>
            )}
          </motion.div>
        ))}
      </div>
      
      {/* Legend */}
      <div className="mt-8 flex flex-wrap justify-center gap-6 p-4 rounded-xl backdrop-blur-xl bg-white/10 dark:bg-white/5 border border-white/20 dark:border-white/10">
        {techStackData.map((category) => (
          <div key={category.name} className="flex items-center gap-2">
            <div
              className="w-4 h-4 rounded-full shadow-lg"
              style={{
                backgroundColor: category.color,
                boxShadow: `0 0 10px ${category.color}50`,
              }}
            />
            <span className="text-gray-900 dark:text-white text-sm font-medium">
              {category.name} ({category.value})
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};

// Statistics Cards Component
const StatisticsCards = ({ statistics }) => {
  const stats = [
    { 
      label: 'Total Files', 
      value: statistics?.total_files?.toLocaleString() || '0', 
      icon: Code, 
      color: '#3B82F6' 
    },
    { 
      label: 'Lines of Code', 
      value: statistics?.total_lines ? (statistics.total_lines > 1000 ? `${(statistics.total_lines / 1000).toFixed(1)}K` : statistics.total_lines.toLocaleString()) : '0', 
      icon: TrendingUp, 
      color: '#10B981' 
    },
    { 
      label: 'Languages Used', 
      value: statistics?.languages_used?.toString() || '0', 
      icon: Star, 
      color: '#F59E0B' 
    },
    { 
      label: 'Tech Stack', 
      value: statistics?.tech_stack_count?.toString() || '0', 
      icon: Zap, 
      color: '#8B5CF6' 
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      {stats.map((stat, index) => (
        <motion.div
          key={stat.label}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: index * 0.1 }}
          className="p-6 rounded-xl backdrop-blur-xl bg-white/10 dark:bg-white/5 border border-white/20 dark:border-white/10 hover:bg-white/20 dark:hover:bg-white/10 transition-all duration-300 hover:shadow-xl hover:scale-105"
        >
          <div className="flex items-center gap-3 mb-3">
            <div 
              className="w-10 h-10 rounded-full flex items-center justify-center shadow-lg"
              style={{ backgroundColor: stat.color }}
            >
              <stat.icon className="w-5 h-5 text-white" />
            </div>
            <div className="text-gray-600 dark:text-gray-400 text-sm font-medium">
              {stat.label}
            </div>
          </div>
          <div className="text-3xl font-bold text-gray-900 dark:text-white">
            {stat.value}
          </div>
        </motion.div>
      ))}
    </div>
  );
};

const LanguagePage = () => {
  const { user, isLoading: userLoading, getUsername } = useUser();
  const [isLoading, setIsLoading] = useState(true);
  const [languageData, setLanguageData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchLanguageData = async () => {
      // Wait for user context to load
      if (userLoading) return;
      
      try {
        setIsLoading(true);
        setError(null);
        
        // Get current user from context
        const username = getUsername();
        
        if (!username) {
          // If no user found, show mock data
          console.log("No user found, using mock data");
          setLanguageData(languageService.getMockLanguageData());
          setIsLoading(false);
          return;
        }
        
        // Try to fetch real data
        const data = await languageService.getUserLanguageStats(username);
        setLanguageData(data);
        
      } catch (err) {
        console.error("Error fetching language data:", err);
        setError(err.message);
        
        // Fallback to mock data on error
        setLanguageData(languageService.getMockLanguageData());
      } finally {
        setIsLoading(false);
      }
    };

    fetchLanguageData();
  }, [userLoading, getUsername]);

  if (userLoading || isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-900">
        <div className="text-center">
          <Loader2 className="animate-spin h-12 w-12 text-purple-500 mx-auto mb-4" />
          <p className="text-gray-300">Loading language data...</p>
        </div>
      </div>
    );
  }

  if (!languageData) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-900">
        <div className="text-center">
          <AlertCircle className="h-12 w-12 text-red-500 mx-auto mb-4" />
          <p className="text-gray-300">Failed to load language data</p>
        </div>
      </div>
    );
  }

  const currentUser = getUsername();

  return (
    <div className="min-h-screen bg-gray-900 transition-colors">
      {/* Floating Orbs Background */}
      <div className="absolute inset-0 pointer-events-none overflow-hidden">
        <div className="absolute top-1/4 right-1/4 w-32 h-32 bg-gradient-to-r from-blue-500/10 to-purple-500/10 rounded-full blur-xl animate-pulse" />
        <div className="absolute bottom-1/3 left-1/4 w-24 h-24 bg-gradient-to-r from-purple-500/10 to-pink-500/10 rounded-full blur-xl animate-pulse delay-1000" />
      </div>

      <div className="container mx-auto px-4 py-8 max-w-7xl relative z-10">
        {/* Header */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-12"
        >
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-blue-600 to-purple-600 rounded-full mb-6 shadow-lg">
            <Code className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-4xl font-bold text-white mb-2">
            Languages & Tech Stack
          </h1>
          <p className="text-gray-300 text-lg">
            {currentUser ? `${currentUser}'s coding languages and technology preferences` : 'Explore coding languages and technology preferences'}
          </p>
          {error && (
            <div className="mt-4 p-3 bg-yellow-900/20 border border-yellow-700 rounded-lg">
              <p className="text-yellow-200 text-sm">
                ⚠️ Using demo data: {error}
              </p>
            </div>
          )}
          {!currentUser && (
            <div className="mt-4 p-3 bg-blue-900/20 border border-blue-700 rounded-lg">
              <p className="text-blue-200 text-sm">
                💡 Sign in to see your personal language statistics
              </p>
            </div>
          )}
        </motion.div>

        {/* Statistics Cards */}
        <StatisticsCards statistics={languageData.statistics} />

        {/* Languages Section */}
        <motion.section 
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="mb-12"
        >
          <h2 className="text-3xl font-bold text-white mb-8 text-center">
            Programming Languages
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {languageData.languages.map((language, index) => (
              <LanguageCard key={language.name} language={language} index={index} />
            ))}
          </div>
        </motion.section>

        {/* Tech Stack Section */}
        <motion.section
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          <h2 className="text-3xl font-bold text-white mb-8 text-center">
            Technology Stack
          </h2>
          <TechStackVisualization techStack={languageData.tech_stack} />
        </motion.section>
      </div>
    </div>
  );
};

export default LanguagePage;