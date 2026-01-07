-- Dynamic Ranking System Views for BroskiesHub V3
-- Phase 4: Real-time ranking views using window functions (no static rank storage)

-- Phase 4.1: Global Rankings View
CREATE OR REPLACE VIEW global_rankings AS
SELECT 
    github_username,
    full_name,
    university,
    district,
    overall_score,
    activity_score,
    primary_language,
    total_stars,
    total_commits,
    work_status,
    graduation_year,
    profile_pic,
    
    -- Global ranking using window functions
    RANK() OVER (ORDER BY overall_score DESC) as global_rank,
    
    -- Global percentile calculation
    ROUND(
        (RANK() OVER (ORDER BY overall_score DESC)::DECIMAL / 
         COUNT(*) OVER () * 100), 2
    ) as global_percentile,
    
    -- Total user count
    COUNT(*) OVER () as total_global_users,
    
    -- System fields
    scan_completed,
    profile_completed,
    is_public,
    created_at,
    updated_at
    
FROM user_profiles 
WHERE scan_completed = TRUE 
  AND overall_score IS NOT NULL
ORDER BY overall_score DESC;

-- Phase 4.1: University Rankings View (Partitioned by University)
CREATE OR REPLACE VIEW university_rankings AS
SELECT 
    github_username,
    full_name,
    university,
    district,
    overall_score,
    activity_score,
    primary_language,
    total_stars,
    total_commits,
    work_status,
    graduation_year,
    profile_pic,
    
    -- University ranking within each university
    RANK() OVER (
        PARTITION BY university 
        ORDER BY overall_score DESC
    ) as university_rank,
    
    -- University percentile calculation
    ROUND(
        (RANK() OVER (PARTITION BY university ORDER BY overall_score DESC)::DECIMAL / 
         COUNT(*) OVER (PARTITION BY university) * 100), 2
    ) as university_percentile,
    
    -- University user count
    COUNT(*) OVER (PARTITION BY university) as university_total_users,
    
    -- Global context
    RANK() OVER (ORDER BY overall_score DESC) as global_rank,
    COUNT(*) OVER () as total_global_users,
    
    -- System fields
    scan_completed,
    profile_completed,
    is_public,
    created_at,
    updated_at
    
FROM user_profiles 
WHERE scan_completed = TRUE 
  AND overall_score IS NOT NULL 
  AND university IS NOT NULL
ORDER BY university, overall_score DESC;

-- Phase 4.1: District Rankings View (Partitioned by District)
CREATE OR REPLACE VIEW district_rankings AS
SELECT 
    github_username,
    full_name,
    university,
    district,
    overall_score,
    activity_score,
    primary_language,
    total_stars,
    total_commits,
    work_status,
    graduation_year,
    profile_pic,
    
    -- District ranking within each district
    RANK() OVER (
        PARTITION BY district 
        ORDER BY overall_score DESC
    ) as district_rank,
    
    -- District percentile calculation
    ROUND(
        (RANK() OVER (PARTITION BY district ORDER BY overall_score DESC)::DECIMAL / 
         COUNT(*) OVER (PARTITION BY district) * 100), 2
    ) as district_percentile,
    
    -- District user count
    COUNT(*) OVER (PARTITION BY district) as district_total_users,
    
    -- Global context
    RANK() OVER (ORDER BY overall_score DESC) as global_rank,
    COUNT(*) OVER () as total_global_users,
    
    -- System fields
    scan_completed,
    profile_completed,
    is_public,
    created_at,
    updated_at
    
FROM user_profiles 
WHERE scan_completed = TRUE 
  AND overall_score IS NOT NULL 
  AND district IS NOT NULL
ORDER BY district, overall_score DESC;

-- Phase 4.2: Comprehensive Multi-Dimensional Rankings View
CREATE OR REPLACE VIEW comprehensive_rankings AS
SELECT 
    p.github_username,
    p.full_name,
    p.university,
    p.district,
    p.overall_score,
    p.activity_score,
    p.acid_scoring,
    p.primary_language,
    p.work_status,
    p.graduation_year,
    p.total_stars,
    p.total_commits,
    p.total_lines,
    p.language_count,
    p.profile_pic,
    p.mobile_number_encrypted,
    
    -- Global Rankings
    RANK() OVER (ORDER BY p.overall_score DESC) as global_rank,
    ROUND((RANK() OVER (ORDER BY p.overall_score DESC)::DECIMAL / 
           COUNT(*) OVER () * 100), 2) as global_percentile,
    
    -- University Rankings (conditional)
    CASE WHEN p.university IS NOT NULL THEN
        RANK() OVER (PARTITION BY p.university ORDER BY p.overall_score DESC)
    END as university_rank,
    CASE WHEN p.university IS NOT NULL THEN
        ROUND((RANK() OVER (PARTITION BY p.university ORDER BY p.overall_score DESC)::DECIMAL / 
               COUNT(*) OVER (PARTITION BY p.university) * 100), 2)
    END as university_percentile,
    
    -- District Rankings (conditional)
    CASE WHEN p.district IS NOT NULL THEN
        RANK() OVER (PARTITION BY p.district ORDER BY p.overall_score DESC)
    END as district_rank,
    CASE WHEN p.district IS NOT NULL THEN
        ROUND((RANK() OVER (PARTITION BY p.district ORDER BY p.overall_score DESC)::DECIMAL / 
               COUNT(*) OVER (PARTITION BY p.district) * 100), 2)
    END as district_percentile,
    
    -- Language-specific Rankings (Phase 4.2)
    CASE WHEN p.primary_language IS NOT NULL THEN
        RANK() OVER (PARTITION BY p.primary_language ORDER BY p.overall_score DESC)
    END as language_rank,
    CASE WHEN p.primary_language IS NOT NULL THEN
        ROUND((RANK() OVER (PARTITION BY p.primary_language ORDER BY p.overall_score DESC)::DECIMAL / 
               COUNT(*) OVER (PARTITION BY p.primary_language) * 100), 2)
    END as language_percentile,
    
    -- Work Status Rankings (for recruiters - Phase 4.2)
    CASE WHEN p.work_status IS NOT NULL THEN
        RANK() OVER (PARTITION BY p.work_status ORDER BY p.overall_score DESC)
    END as work_status_rank,
    CASE WHEN p.work_status IS NOT NULL THEN
        ROUND((RANK() OVER (PARTITION BY p.work_status ORDER BY p.overall_score DESC)::DECIMAL / 
               COUNT(*) OVER (PARTITION BY p.work_status) * 100), 2)
    END as work_status_percentile,
    
    -- Graduation Year Rankings
    CASE WHEN p.graduation_year IS NOT NULL THEN
        RANK() OVER (PARTITION BY p.graduation_year ORDER BY p.overall_score DESC)
    END as graduation_year_rank,
    
    -- Total counts for context
    COUNT(*) OVER () as total_global_users,
    COUNT(*) OVER (PARTITION BY p.university) as total_university_users,
    COUNT(*) OVER (PARTITION BY p.district) as total_district_users,
    COUNT(*) OVER (PARTITION BY p.primary_language) as total_language_users,
    COUNT(*) OVER (PARTITION BY p.work_status) as total_work_status_users,
    
    -- System fields
    p.scan_completed,
    p.profile_completed,
    p.is_public,
    p.created_at,
    p.updated_at

FROM user_profiles p
WHERE p.scan_completed = TRUE 
  AND p.overall_score IS NOT NULL
ORDER BY p.overall_score DESC;

-- Phase 4.2: Recruiter-Optimized View (Public profiles only)
CREATE OR REPLACE VIEW recruiter_rankings AS
SELECT 
    cr.*
FROM comprehensive_rankings cr
JOIN user_profiles p ON cr.github_username = p.github_username
WHERE p.is_public = TRUE 
  AND p.profile_completed = TRUE
  AND p.scan_completed = TRUE
ORDER BY cr.overall_score DESC;

-- Performance optimization: Create materialized view for heavy queries
-- This can be refreshed periodically for better performance
CREATE MATERIALIZED VIEW IF NOT EXISTS comprehensive_rankings_materialized AS
SELECT * FROM comprehensive_rankings;

-- Create unique index on materialized view for fast lookups
CREATE UNIQUE INDEX IF NOT EXISTS idx_comprehensive_rankings_mat_username 
ON comprehensive_rankings_materialized(github_username);

-- Create index for ranking queries
CREATE INDEX IF NOT EXISTS idx_comprehensive_rankings_mat_global_rank 
ON comprehensive_rankings_materialized(global_rank);

-- Function to refresh materialized view
CREATE OR REPLACE FUNCTION refresh_ranking_materialized_view()
RETURNS void AS $$
BEGIN
    REFRESH MATERIALIZED VIEW CONCURRENTLY comprehensive_rankings_materialized;
END;
$$ LANGUAGE plpgsql;

-- Comments for documentation
COMMENT ON VIEW global_rankings IS 'Real-time global rankings using window functions - no static rank storage';
COMMENT ON VIEW university_rankings IS 'Real-time university rankings partitioned by university';
COMMENT ON VIEW district_rankings IS 'Real-time district rankings partitioned by district';
COMMENT ON VIEW comprehensive_rankings IS 'Multi-dimensional rankings with all ranking dimensions';
COMMENT ON VIEW recruiter_rankings IS 'Recruiter-optimized view with public profiles only';
COMMENT ON MATERIALIZED VIEW comprehensive_rankings_materialized IS 'Materialized view for performance optimization - refresh periodically';