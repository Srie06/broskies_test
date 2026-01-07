-- PostgreSQL JSONB Integration Schema for BroskiesHub V3
-- Enhanced master table with 40+ columns for comprehensive user profiles

-- Create database (run manually if needed)
-- CREATE DATABASE broskieshub_v3;

-- Connect to the database
-- \c broskieshub_v3;

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Master user_profiles table optimized for instant loading and ranking
CREATE TABLE IF NOT EXISTS user_profiles (
    -- Primary identifier
    id SERIAL PRIMARY KEY,
    github_username VARCHAR(100) UNIQUE NOT NULL,
    
    -- Profile information (indexed for search)
    email VARCHAR(255),
    full_name VARCHAR(200),
    profile_pic TEXT,
    company VARCHAR(200),
    bio TEXT,
    description TEXT,
    links JSONB,  -- Social links, portfolio, etc.
    
    -- Geographic data (indexed for ranking)
    university VARCHAR(200),
    district VARCHAR(100),
    
    -- Professional status (indexed for recruiter filtering)
    work_status VARCHAR(50),  -- 'ready_to_work', 'work_after_graduation', 'not_available'
    graduation_year INTEGER,
    mobile_number_encrypted TEXT,  -- Encrypted for privacy
    
    -- GitHub profile data
    github_created_on TIMESTAMP WITH TIME ZONE,
    github_updated_on TIMESTAMP WITH TIME ZONE,
    longest_streak INTEGER DEFAULT 0,
    
    -- Repository statistics
    repos_fetched INTEGER DEFAULT 0,
    displayed_repos INTEGER DEFAULT 0,
    repo_count INTEGER DEFAULT 0,
    repo_evaluated INTEGER DEFAULT 0,
    
    -- Scoring data (indexed for ranking)
    overall_score DECIMAL(5,2),
    activity_score DECIMAL(5,2),
    acid_scoring DECIMAL(5,2),
    importance_score DECIMAL(5,2),
    importance_category VARCHAR(50),  -- 'flagship', 'significant', 'supporting'
    
    -- Code metrics (extracted from JSONB for fast queries)
    total_stars INTEGER DEFAULT 0,
    total_forks INTEGER DEFAULT 0,
    total_commits INTEGER DEFAULT 0,
    total_lines BIGINT DEFAULT 0,
    total_files INTEGER DEFAULT 0,
    
    -- Language analysis
    language_count INTEGER DEFAULT 0,
    primary_language VARCHAR(50),
    
    -- Temporal data
    scan_date DATE,
    scan_time TIME,
    
    -- Social metrics
    followers INTEGER DEFAULT 0,
    following INTEGER DEFAULT 0,
    public_repos INTEGER DEFAULT 0,
    
    -- Master analysis column (JSONB) - Contains nested V3 data
    v3_analysis_data JSONB,
    
    -- System fields
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    scan_completed BOOLEAN DEFAULT FALSE,
    profile_completed BOOLEAN DEFAULT FALSE,
    is_public BOOLEAN DEFAULT TRUE,  -- Visibility for recruiters
    
    -- Constraints
    CONSTRAINT valid_scores CHECK (
        (overall_score IS NULL OR (overall_score >= 0 AND overall_score <= 100)) AND
        (activity_score IS NULL OR (activity_score >= 0 AND activity_score <= 100)) AND
        (acid_scoring IS NULL OR (acid_scoring >= 0 AND acid_scoring <= 100)) AND
        (importance_score IS NULL OR (importance_score >= 0 AND importance_score <= 100))
    ),
    CONSTRAINT valid_work_status CHECK (
        work_status IS NULL OR work_status IN ('ready_to_work', 'work_after_graduation', 'not_available')
    ),
    CONSTRAINT valid_importance_category CHECK (
        importance_category IS NULL OR importance_category IN ('flagship', 'significant', 'supporting')
    )
);

-- Create comprehensive indexing strategy (20+ indexes)

-- Primary indexes for instant profile loading
CREATE UNIQUE INDEX IF NOT EXISTS idx_user_profiles_github_username 
ON user_profiles(github_username);

-- Ranking indexes (B-Tree for fast sorting) - Core ranking fields
CREATE INDEX IF NOT EXISTS idx_user_profiles_overall_score 
ON user_profiles(overall_score DESC) 
WHERE scan_completed = TRUE;

CREATE INDEX IF NOT EXISTS idx_user_profiles_university_score 
ON user_profiles(university, overall_score DESC) 
WHERE scan_completed = TRUE AND university IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_user_profiles_district_score 
ON user_profiles(district, overall_score DESC) 
WHERE scan_completed = TRUE AND district IS NOT NULL;

-- Multi-dimensional ranking indexes for complex queries
CREATE INDEX IF NOT EXISTS idx_user_profiles_university_district_score 
ON user_profiles(university, district, overall_score DESC) 
WHERE scan_completed = TRUE AND university IS NOT NULL AND district IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_user_profiles_work_status_score 
ON user_profiles(work_status, overall_score DESC) 
WHERE scan_completed = TRUE AND work_status IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_user_profiles_graduation_year_score 
ON user_profiles(graduation_year, overall_score DESC) 
WHERE scan_completed = TRUE AND graduation_year IS NOT NULL;

-- Language-based ranking indexes
CREATE INDEX IF NOT EXISTS idx_user_profiles_primary_language_score 
ON user_profiles(primary_language, overall_score DESC) 
WHERE scan_completed = TRUE AND primary_language IS NOT NULL;

-- Search indexes for recruiter portal
CREATE INDEX IF NOT EXISTS idx_user_profiles_company 
ON user_profiles(company) 
WHERE company IS NOT NULL AND is_public = TRUE;

CREATE INDEX IF NOT EXISTS idx_user_profiles_full_name 
ON user_profiles(full_name) 
WHERE full_name IS NOT NULL AND is_public = TRUE;

CREATE INDEX IF NOT EXISTS idx_user_profiles_university 
ON user_profiles(university) 
WHERE university IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_user_profiles_district 
ON user_profiles(district) 
WHERE district IS NOT NULL;

-- Code metrics indexes for filtering
CREATE INDEX IF NOT EXISTS idx_user_profiles_total_stars 
ON user_profiles(total_stars DESC) 
WHERE scan_completed = TRUE;

CREATE INDEX IF NOT EXISTS idx_user_profiles_total_commits 
ON user_profiles(total_commits DESC) 
WHERE scan_completed = TRUE;

CREATE INDEX IF NOT EXISTS idx_user_profiles_language_count 
ON user_profiles(language_count DESC) 
WHERE scan_completed = TRUE;

-- JSONB indexes for complex queries
CREATE INDEX IF NOT EXISTS idx_user_profiles_v3_analysis_gin 
ON user_profiles USING GIN(v3_analysis_data);

-- Specific JSONB path indexes for common queries
CREATE INDEX IF NOT EXISTS idx_user_profiles_languages 
ON user_profiles USING GIN((v3_analysis_data->'languages'));

CREATE INDEX IF NOT EXISTS idx_user_profiles_repositories 
ON user_profiles USING GIN((v3_analysis_data->'repositories'));

CREATE INDEX IF NOT EXISTS idx_user_profiles_code_metrics 
ON user_profiles USING GIN((v3_analysis_data->'code_metrics'));

-- Composite indexes for recruiter searches
CREATE INDEX IF NOT EXISTS idx_user_profiles_recruiter_search 
ON user_profiles(university, work_status, primary_language, overall_score DESC) 
WHERE scan_completed = TRUE AND is_public = TRUE AND profile_completed = TRUE;

-- Temporal indexes
CREATE INDEX IF NOT EXISTS idx_user_profiles_scan_date 
ON user_profiles(scan_date DESC);

CREATE INDEX IF NOT EXISTS idx_user_profiles_updated_at 
ON user_profiles(updated_at DESC);

CREATE INDEX IF NOT EXISTS idx_user_profiles_github_created_on 
ON user_profiles(github_created_on DESC);

-- Status-based indexes
CREATE INDEX IF NOT EXISTS idx_user_profiles_profile_completed 
ON user_profiles(profile_completed, overall_score DESC) 
WHERE scan_completed = TRUE;

CREATE INDEX IF NOT EXISTS idx_user_profiles_public_profiles 
ON user_profiles(is_public, overall_score DESC) 
WHERE scan_completed = TRUE AND profile_completed = TRUE;

-- Create trigger for updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_user_profiles_updated_at 
    BEFORE UPDATE ON user_profiles 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Create sample JSONB structure comment for reference
COMMENT ON COLUMN user_profiles.v3_analysis_data IS 
'JSONB structure: {
  "languages": [{"name": "Python", "count": 15, "percentage": 45.5, "total_lines": 25000, "used_in_repo_count": 15}],
  "repositories": [{"name": "project", "stars": 150, "importance_score": 85.5, "complexity_analysis": {...}}],
  "code_metrics": {"total_lines": 125000, "complexity_score": 78.5, "documentation_ratio": 0.65},
  "categories": {"flagship": 3, "significant": 8, "supporting": 12},
  "discovery_insights": {"language_distribution": {...}, "popularity_stats": {...}},
  "detailed_analysis": {"success_rate": 91.3, "processing_time_minutes": 4.2},
  "github_profile": {"contributions_last_year": 1250, "longest_streak": 45},
  "ranking_context": {"global_percentile": 85.5, "language_ranks": {...}}
}';

-- Grant permissions (adjust as needed for your setup)
-- GRANT ALL PRIVILEGES ON user_profiles TO broskieshub_app;
-- GRANT USAGE, SELECT ON SEQUENCE user_profiles_id_seq TO broskieshub_app;

-- Create database statistics view
CREATE OR REPLACE VIEW database_stats AS
SELECT 
    'user_profiles' as table_name,
    COUNT(*) as total_records,
    COUNT(*) FILTER (WHERE scan_completed = TRUE) as completed_scans,
    COUNT(*) FILTER (WHERE profile_completed = TRUE) as completed_profiles,
    COUNT(*) FILTER (WHERE is_public = TRUE) as public_profiles,
    AVG(overall_score) FILTER (WHERE overall_score IS NOT NULL) as avg_overall_score,
    MAX(overall_score) as max_overall_score,
    MIN(overall_score) as min_overall_score,
    COUNT(DISTINCT university) FILTER (WHERE university IS NOT NULL) as unique_universities,
    COUNT(DISTINCT district) FILTER (WHERE district IS NOT NULL) as unique_districts,
    COUNT(DISTINCT primary_language) FILTER (WHERE primary_language IS NOT NULL) as unique_languages
FROM user_profiles;

-- Create index usage monitoring view
CREATE OR REPLACE VIEW index_usage_stats AS
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_tup_read,
    idx_tup_fetch,
    idx_scan
FROM pg_stat_user_indexes 
WHERE tablename = 'user_profiles'
ORDER BY idx_scan DESC;

-- Success message
SELECT 'PostgreSQL JSONB Integration Schema created successfully!' as status;