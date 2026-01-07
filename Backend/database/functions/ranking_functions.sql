-- PostgreSQL Functions for Dynamic Ranking System
-- Phase 4.3 & 4.4: PL/pgSQL functions for ranking queries

-- Phase 4.3: Get User Rankings Function
CREATE OR REPLACE FUNCTION get_user_rankings(p_github_username VARCHAR)
RETURNS TABLE (
    github_username VARCHAR,
    full_name VARCHAR,
    university VARCHAR,
    district VARCHAR,
    overall_score DECIMAL,
    primary_language VARCHAR,
    work_status VARCHAR,
    
    -- Global rankings
    global_rank BIGINT,
    global_percentile DECIMAL,
    total_global_users BIGINT,
    
    -- University rankings
    university_rank BIGINT,
    university_percentile DECIMAL,
    total_university_users BIGINT,
    
    -- District rankings
    district_rank BIGINT,
    district_percentile DECIMAL,
    total_district_users BIGINT,
    
    -- Language rankings
    language_rank BIGINT,
    language_percentile DECIMAL,
    total_language_users BIGINT,
    
    -- Work status rankings
    work_status_rank BIGINT,
    work_status_percentile DECIMAL,
    total_work_status_users BIGINT,
    
    -- Additional context
    graduation_year_rank BIGINT,
    total_stars INTEGER,
    total_commits INTEGER,
    profile_completed BOOLEAN,
    is_public BOOLEAN
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        cr.github_username,
        cr.full_name,
        cr.university,
        cr.district,
        cr.overall_score,
        cr.primary_language,
        cr.work_status,
        
        -- Global rankings
        cr.global_rank,
        cr.global_percentile,
        cr.total_global_users,
        
        -- University rankings
        cr.university_rank,
        cr.university_percentile,
        cr.total_university_users,
        
        -- District rankings
        cr.district_rank,
        cr.district_percentile,
        cr.total_district_users,
        
        -- Language rankings
        cr.language_rank,
        cr.language_percentile,
        cr.total_language_users,
        
        -- Work status rankings
        cr.work_status_rank,
        cr.work_status_percentile,
        cr.total_work_status_users,
        
        -- Additional context
        cr.graduation_year_rank,
        cr.total_stars,
        cr.total_commits,
        cr.profile_completed,
        cr.is_public
        
    FROM comprehensive_rankings cr
    WHERE cr.github_username = p_github_username;
END;
$$ LANGUAGE plpgsql;

-- Phase 4.4: Get Recruiter Candidates Function
CREATE OR REPLACE FUNCTION get_recruiter_candidates(
    p_university VARCHAR DEFAULT NULL,
    p_district VARCHAR DEFAULT NULL,
    p_work_status VARCHAR DEFAULT NULL,
    p_primary_language VARCHAR DEFAULT NULL,
    p_min_score DECIMAL DEFAULT 0,
    p_graduation_year INTEGER DEFAULT NULL,
    p_limit INTEGER DEFAULT 50,
    p_offset INTEGER DEFAULT 0
)
RETURNS TABLE (
    github_username VARCHAR,
    full_name VARCHAR,
    university VARCHAR,
    district VARCHAR,
    overall_score DECIMAL,
    activity_score DECIMAL,
    primary_language VARCHAR,
    work_status VARCHAR,
    graduation_year INTEGER,
    total_stars INTEGER,
    total_commits INTEGER,
    total_lines BIGINT,
    language_count INTEGER,
    
    -- Rankings
    global_rank BIGINT,
    global_percentile DECIMAL,
    university_rank BIGINT,
    university_percentile DECIMAL,
    district_rank BIGINT,
    district_percentile DECIMAL,
    language_rank BIGINT,
    work_status_rank BIGINT,
    
    -- Contact info (for qualified recruiters)
    profile_pic TEXT,
    mobile_number_encrypted TEXT,
    
    -- Profile completion status
    profile_completed BOOLEAN,
    scan_completed BOOLEAN,
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        cr.github_username,
        cr.full_name,
        cr.university,
        cr.district,
        cr.overall_score,
        cr.activity_score,
        cr.primary_language,
        cr.work_status,
        cr.graduation_year,
        cr.total_stars,
        cr.total_commits,
        cr.total_lines,
        cr.language_count,
        
        -- Rankings
        cr.global_rank,
        cr.global_percentile,
        cr.university_rank,
        cr.university_percentile,
        cr.district_rank,
        cr.district_percentile,
        cr.language_rank,
        cr.work_status_rank,
        
        -- Contact info
        cr.profile_pic,
        CASE WHEN cr.is_public = TRUE THEN cr.mobile_number_encrypted END,
        
        -- Status
        cr.profile_completed,
        cr.scan_completed,
        cr.created_at,
        cr.updated_at
        
    FROM comprehensive_rankings cr
    WHERE 
        -- Filter conditions
        (p_university IS NULL OR cr.university = p_university) AND
        (p_district IS NULL OR cr.district = p_district) AND
        (p_work_status IS NULL OR cr.work_status = p_work_status) AND
        (p_primary_language IS NULL OR cr.primary_language = p_primary_language) AND
        (p_graduation_year IS NULL OR cr.graduation_year = p_graduation_year) AND
        cr.overall_score >= p_min_score AND
        
        -- Recruiter visibility filters
        cr.is_public = TRUE AND
        cr.profile_completed = TRUE AND
        cr.scan_completed = TRUE
        
    ORDER BY cr.overall_score DESC
    LIMIT p_limit OFFSET p_offset;
END;
$$ LANGUAGE plpgsql;

-- Advanced Recruiter Search with Multiple Filters
CREATE OR REPLACE FUNCTION search_recruiter_candidates_advanced(
    p_filters JSONB DEFAULT '{}'::JSONB,
    p_sort_by VARCHAR DEFAULT 'overall_score',
    p_sort_order VARCHAR DEFAULT 'DESC',
    p_limit INTEGER DEFAULT 50,
    p_offset INTEGER DEFAULT 0
)
RETURNS TABLE (
    github_username VARCHAR,
    full_name VARCHAR,
    university VARCHAR,
    district VARCHAR,
    overall_score DECIMAL,
    primary_language VARCHAR,
    work_status VARCHAR,
    total_stars INTEGER,
    global_rank BIGINT,
    university_rank BIGINT,
    district_rank BIGINT,
    profile_pic TEXT,
    mobile_number_encrypted TEXT
) AS $$
DECLARE
    query_sql TEXT;
    where_conditions TEXT[] := ARRAY[]::TEXT[];
    order_clause TEXT;
BEGIN
    -- Build dynamic WHERE conditions based on JSONB filters
    IF p_filters ? 'university' THEN
        where_conditions := array_append(where_conditions, 
            format('cr.university = %L', p_filters->>'university'));
    END IF;
    
    IF p_filters ? 'district' THEN
        where_conditions := array_append(where_conditions, 
            format('cr.district = %L', p_filters->>'district'));
    END IF;
    
    IF p_filters ? 'work_status' THEN
        where_conditions := array_append(where_conditions, 
            format('cr.work_status = %L', p_filters->>'work_status'));
    END IF;
    
    IF p_filters ? 'primary_language' THEN
        where_conditions := array_append(where_conditions, 
            format('cr.primary_language = %L', p_filters->>'primary_language'));
    END IF;
    
    IF p_filters ? 'min_score' THEN
        where_conditions := array_append(where_conditions, 
            format('cr.overall_score >= %s', p_filters->>'min_score'));
    END IF;
    
    IF p_filters ? 'max_score' THEN
        where_conditions := array_append(where_conditions, 
            format('cr.overall_score <= %s', p_filters->>'max_score'));
    END IF;
    
    IF p_filters ? 'graduation_year' THEN
        where_conditions := array_append(where_conditions, 
            format('cr.graduation_year = %s', p_filters->>'graduation_year'));
    END IF;
    
    IF p_filters ? 'min_stars' THEN
        where_conditions := array_append(where_conditions, 
            format('cr.total_stars >= %s', p_filters->>'min_stars'));
    END IF;
    
    -- Build ORDER BY clause
    order_clause := format('ORDER BY cr.%I %s', p_sort_by, p_sort_order);
    
    -- Build complete query
    query_sql := format('
        SELECT 
            cr.github_username,
            cr.full_name,
            cr.university,
            cr.district,
            cr.overall_score,
            cr.primary_language,
            cr.work_status,
            cr.total_stars,
            cr.global_rank,
            cr.university_rank,
            cr.district_rank,
            cr.profile_pic,
            CASE WHEN cr.is_public = TRUE THEN cr.mobile_number_encrypted END
        FROM comprehensive_rankings cr
        WHERE 
            cr.is_public = TRUE AND
            cr.profile_completed = TRUE AND
            cr.scan_completed = TRUE
            %s
        %s
        LIMIT %s OFFSET %s',
        CASE 
            WHEN array_length(where_conditions, 1) > 0 
            THEN ' AND ' || array_to_string(where_conditions, ' AND ')
            ELSE ''
        END,
        order_clause,
        p_limit,
        p_offset
    );
    
    -- Execute dynamic query
    RETURN QUERY EXECUTE query_sql;
END;
$$ LANGUAGE plpgsql;

-- Get Leaderboard Function
CREATE OR REPLACE FUNCTION get_leaderboard(
    p_scope VARCHAR DEFAULT 'global',
    p_scope_value VARCHAR DEFAULT NULL,
    p_limit INTEGER DEFAULT 100,
    p_offset INTEGER DEFAULT 0
)
RETURNS TABLE (
    github_username VARCHAR,
    full_name VARCHAR,
    university VARCHAR,
    district VARCHAR,
    overall_score DECIMAL,
    primary_language VARCHAR,
    work_status VARCHAR,
    total_stars INTEGER,
    total_commits INTEGER,
    rank_position BIGINT,
    percentile_position DECIMAL,
    profile_pic TEXT
) AS $$
BEGIN
    IF p_scope = 'global' THEN
        RETURN QUERY
        SELECT 
            gr.github_username,
            gr.full_name,
            gr.university,
            gr.district,
            gr.overall_score,
            gr.primary_language,
            gr.work_status,
            gr.total_stars,
            gr.total_commits,
            gr.global_rank,
            gr.global_percentile,
            gr.profile_pic
        FROM global_rankings gr
        WHERE gr.is_public = TRUE
        ORDER BY gr.global_rank
        LIMIT p_limit OFFSET p_offset;
        
    ELSIF p_scope = 'university' AND p_scope_value IS NOT NULL THEN
        RETURN QUERY
        SELECT 
            ur.github_username,
            ur.full_name,
            ur.university,
            ur.district,
            ur.overall_score,
            ur.primary_language,
            ur.work_status,
            ur.total_stars,
            ur.total_commits,
            ur.university_rank,
            ur.university_percentile,
            ur.profile_pic
        FROM university_rankings ur
        WHERE ur.university = p_scope_value
          AND ur.is_public = TRUE
        ORDER BY ur.university_rank
        LIMIT p_limit OFFSET p_offset;
        
    ELSIF p_scope = 'district' AND p_scope_value IS NOT NULL THEN
        RETURN QUERY
        SELECT 
            dr.github_username,
            dr.full_name,
            dr.university,
            dr.district,
            dr.overall_score,
            dr.primary_language,
            dr.work_status,
            dr.total_stars,
            dr.total_commits,
            dr.district_rank,
            dr.district_percentile,
            dr.profile_pic
        FROM district_rankings dr
        WHERE dr.district = p_scope_value
          AND dr.is_public = TRUE
        ORDER BY dr.district_rank
        LIMIT p_limit OFFSET p_offset;
        
    ELSIF p_scope = 'language' AND p_scope_value IS NOT NULL THEN
        RETURN QUERY
        SELECT 
            cr.github_username,
            cr.full_name,
            cr.university,
            cr.district,
            cr.overall_score,
            cr.primary_language,
            cr.work_status,
            cr.total_stars,
            cr.total_commits,
            cr.language_rank,
            cr.language_percentile,
            cr.profile_pic
        FROM comprehensive_rankings cr
        WHERE cr.primary_language = p_scope_value
          AND cr.is_public = TRUE
        ORDER BY cr.language_rank
        LIMIT p_limit OFFSET p_offset;
        
    ELSE
        -- Default to global if invalid scope
        RETURN QUERY
        SELECT 
            gr.github_username,
            gr.full_name,
            gr.university,
            gr.district,
            gr.overall_score,
            gr.primary_language,
            gr.work_status,
            gr.total_stars,
            gr.total_commits,
            gr.global_rank,
            gr.global_percentile,
            gr.profile_pic
        FROM global_rankings gr
        WHERE gr.is_public = TRUE
        ORDER BY gr.global_rank
        LIMIT p_limit OFFSET p_offset;
    END IF;
END;
$$ LANGUAGE plpgsql;

-- Performance monitoring function
CREATE OR REPLACE FUNCTION get_ranking_performance_stats()
RETURNS TABLE (
    view_name TEXT,
    avg_query_time_ms DECIMAL,
    total_queries BIGINT,
    cache_hit_ratio DECIMAL
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        'comprehensive_rankings'::TEXT,
        0.0::DECIMAL, -- Placeholder - would need pg_stat_statements extension
        0::BIGINT,
        0.0::DECIMAL;
END;
$$ LANGUAGE plpgsql;

-- Comments for documentation
COMMENT ON FUNCTION get_user_rankings(VARCHAR) IS 'Phase 4.3: Get comprehensive ranking data for a single user';
COMMENT ON FUNCTION get_recruiter_candidates(VARCHAR, VARCHAR, VARCHAR, VARCHAR, DECIMAL, INTEGER, INTEGER, INTEGER) IS 'Phase 4.4: Get filtered candidates for recruiters with pagination';
COMMENT ON FUNCTION search_recruiter_candidates_advanced(JSONB, VARCHAR, VARCHAR, INTEGER, INTEGER) IS 'Advanced recruiter search with dynamic JSONB filters';
COMMENT ON FUNCTION get_leaderboard(VARCHAR, VARCHAR, INTEGER, INTEGER) IS 'Get leaderboard for different scopes (global, university, district, language)';
COMMENT ON FUNCTION get_ranking_performance_stats() IS 'Monitor ranking query performance';