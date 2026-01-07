# BroskiesHub V3 Database System

PostgreSQL JSONB Integration with comprehensive user profile management, real-time ranking, and optimized recruiter portal support.

## 📁 Directory Structure

```
backend/database/
├── README.md                 # This file
├── config.py                 # Database configuration and connection pooling
├── schema.sql               # Complete database schema with indexes and views
├── models/                  # SQLAlchemy models
│   ├── __init__.py
│   └── user_profile.py      # Enhanced UserProfile model with 40+ columns
├── services/                # Database service layer
│   ├── __init__.py
│   └── database_service.py  # CRUD operations and business logic
├── migrations/              # Database migrations and setup
│   ├── __init__.py
│   └── init_database.py     # Database initialization script
├── utils/                   # Database utilities
│   ├── __init__.py
│   └── encryption.py        # Mobile number encryption utilities
└── test_setup.py           # Test script to verify setup
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements_postgresql.txt
```

### 2. Configure Environment

Update your `.env` file with PostgreSQL settings:

```env
# PostgreSQL Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/broskieshub_v3
ENCRYPTION_KEY=your_generated_encryption_key_here
```

### 3. Initialize Database

```bash
# Run the initialization script
python database/migrations/init_database.py

# Or manually create database and run schema
createdb broskieshub_v3
psql broskieshub_v3 < database/schema.sql
```

### 4. Test Setup

```bash
python database/test_setup.py
```

## 🏗️ Database Schema

### Master Table: `user_profiles`

The core table with 40+ columns optimized for instant loading and ranking:

#### Profile Information
- `github_username` (VARCHAR, UNIQUE) - Primary identifier
- `email`, `full_name`, `profile_pic`, `company`, `bio`, `description`
- `links` (JSONB) - Social links and portfolio

#### Geographic & Professional
- `university`, `district` - Indexed for regional rankings
- `work_status` - 'ready_to_work', 'work_after_graduation', 'not_available'
- `graduation_year`, `mobile_number_encrypted`

#### GitHub Data
- `github_created_on`, `github_updated_on`, `longest_streak`
- `repos_fetched`, `displayed_repos`, `repo_count`, `repo_evaluated`

#### Scoring & Metrics
- `overall_score`, `activity_score`, `acid_scoring`, `importance_score`
- `total_stars`, `total_commits`, `total_lines`, `total_files`
- `language_count`, `primary_language`

#### Master Analysis (JSONB)
- `v3_analysis_data` - Complete V3 analysis results in JSONB format

### JSONB Structure

```json
{
  "languages": [
    {
      "name": "Python",
      "count": 15,
      "percentage": 45.5,
      "total_lines": 25000,
      "used_in_repo_count": 15
    }
  ],
  "repositories": [
    {
      "name": "awesome-project",
      "stars": 150,
      "importance_score": 85.5,
      "importance_category": "flagship",
      "complexity_analysis": {...}
    }
  ],
  "code_metrics": {
    "total_lines": 125000,
    "complexity_score": 78.5,
    "documentation_ratio": 0.65
  },
  "categories": {
    "flagship": 3,
    "significant": 8,
    "supporting": 12
  }
}
```

## 🔍 Indexing Strategy

### 20+ Optimized Indexes

1. **Primary Indexes**: `github_username` (unique)
2. **Ranking Indexes**: `overall_score`, `university+score`, `district+score`
3. **Multi-dimensional**: `university+district+score`, `work_status+score`
4. **Search Indexes**: `company`, `full_name`, `university`, `district`
5. **JSONB Indexes**: GIN indexes on `v3_analysis_data` and specific paths
6. **Composite**: Recruiter search optimization
7. **Temporal**: `scan_date`, `updated_at`, `github_created_on`

## 🛠️ Usage Examples

### Basic Operations

```python
from database.services.database_service import DatabaseService

db = DatabaseService()

# Save V3 analysis results
analysis_data = {...}  # V3 analysis results
success = db.save_user_to_db(analysis_data)

# Get user profile
profile = db.get_user_profile('username', include_sensitive=True)

# Update profile completion
profile_data = {
    'full_name': 'John Doe',
    'university': 'MIT',
    'district': 'Cambridge',
    'work_status': 'ready_to_work'
}
db.update_profile_completion('username', profile_data)

# Get database statistics
stats = db.get_database_stats()
```

### Model Usage

```python
from database.models.user_profile import UserProfile

# Access JSONB data
user = session.query(UserProfile).filter_by(github_username='username').first()

languages = user.get_languages()
repositories = user.get_repositories()
flagship_repos = user.get_flagship_repos()
code_metrics = user.get_code_metrics()

# Encryption
user.encrypt_mobile_number('+1234567890')
decrypted = user.decrypt_mobile_number()

# Helper methods
completion_pct = user.get_completion_percentage()
is_visible = user.is_recruiter_visible()
activity_level = user.get_activity_level()
skill_level = user.get_skill_level()
```

## 🔐 Security Features

### Mobile Number Encryption
- Uses Fernet symmetric encryption
- Automatic encryption/decryption in model
- Key management through environment variables

### Access Control
- Role-based database permissions
- Row-level security for public profiles
- Parameterized queries prevent SQL injection

## 📊 Performance Optimizations

### Connection Pooling
- Pool size: 20 connections
- Max overflow: 30 connections
- Connection recycling: 1 hour
- Health checks enabled

### Query Optimization
- Partial indexes with WHERE clauses
- GIN indexes for JSONB queries
- Composite indexes for complex searches
- Query plan monitoring

## 🧪 Testing

Run the test suite to verify setup:

```bash
python database/test_setup.py
```

Tests include:
- Database connection
- Encryption functionality
- CRUD operations
- JSONB data handling
- Statistics retrieval

## 📈 Monitoring

### Database Statistics
- Table sizes and index usage
- Connection pool metrics
- Query performance tracking
- User distribution analytics

### Views Available
- `database_stats` - Overall statistics
- `index_usage_stats` - Index utilization

## 🔧 Maintenance

### Regular Tasks
- `VACUUM ANALYZE` for performance
- Index maintenance and optimization
- Connection pool monitoring
- Backup verification

### Backup Strategy
- Daily automated backups
- Point-in-time recovery (PITR)
- Backup verification and testing
- 30-day retention policy

## 🚨 Troubleshooting

### Common Issues

1. **Connection Failed**
   - Check DATABASE_URL in .env
   - Verify PostgreSQL is running
   - Check firewall settings

2. **Encryption Errors**
   - Verify ENCRYPTION_KEY in .env
   - Check key format (Fernet compatible)

3. **Index Creation Failed**
   - Check PostgreSQL version (11+)
   - Verify table exists
   - Check permissions

4. **JSONB Queries Slow**
   - Verify GIN indexes exist
   - Check query structure
   - Use EXPLAIN ANALYZE

## 📚 References

- [PostgreSQL JSONB Documentation](https://www.postgresql.org/docs/current/datatype-json.html)
- [SQLAlchemy PostgreSQL Dialect](https://docs.sqlalchemy.org/en/14/dialects/postgresql.html)
- [Fernet Encryption](https://cryptography.io/en/latest/fernet/)

---

**Status**: ✅ Phase 1 & 2 Complete - Database Schema & SQLAlchemy Models implemented
**Next**: Phase 3 - Upsert Logic & Data Operations