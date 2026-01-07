# PostgreSQL Setup Guide for BroskiesHub V3

## Quick Setup with Docker (Recommended)

### 1. Install Docker
Download and install Docker Desktop from https://www.docker.com/products/docker-desktop

### 2. Run PostgreSQL Container
```powershell
# Pull and run PostgreSQL 15
docker run --name broskieshub-postgres -e POSTGRES_PASSWORD=password -p 5432:5432 -d postgres:15

# Create the database
docker exec -it broskieshub-postgres psql -U postgres -c "CREATE DATABASE broskieshub_v3;"

# Verify connection
docker exec -it broskieshub-postgres psql -U postgres -c "SELECT version();"
```

### 3. Update .env File
```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/broskieshub_v3
```

### 4. Initialize Database
```powershell
cd backend
python database/migrations/init_database.py
```

### 5. Test Setup
```powershell
python test_database_integration.py
```

## Alternative: Local PostgreSQL Installation

### Windows Installation

#### Option 1: Official PostgreSQL Installer
1. Download PostgreSQL from https://www.postgresql.org/download/windows/
2. Run the installer and follow the setup wizard
3. Set a password for the `postgres` user (remember this!)
4. Default port is 5432 (keep this)
5. Start PostgreSQL service

#### Option 2: Using Chocolatey
```powershell
choco install postgresql
```

#### Option 3: Using Scoop
```powershell
scoop install postgresql
```

### Create Database Manually
```sql
-- Connect to PostgreSQL
psql -U postgres -h localhost -p 5432

-- Create database
CREATE DATABASE broskieshub_v3;

-- Connect to the database
\c broskieshub_v3;

-- Verify
SELECT current_database();

-- Exit
\q
```

## Configuration

### Update .env file
```env
# For local PostgreSQL (adjust password)
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/broskieshub_v3

# For Docker PostgreSQL
DATABASE_URL=postgresql://postgres:password@localhost:5432/broskieshub_v3

# Encryption key (already generated)
ENCRYPTION_KEY=3YVDXCurPjBmHGJ09QEb4TnJeF6WcLCHgeoyOJ-yKP4=
```

## Verification Commands

### Test PostgreSQL Connection
```powershell
# Direct connection test
psql -U postgres -h localhost -p 5432 -c "SELECT version();"

# Using Docker
docker exec -it broskieshub-postgres psql -U postgres -c "SELECT version();"
```

### Test BroskiesHub Database
```powershell
cd backend
python -c "from database.config import test_connection; print(test_connection())"
```

## Troubleshooting

### Common Issues

1. **Connection Refused**
   - Check if PostgreSQL is running: `docker ps` or Windows Services
   - Verify port 5432 is not blocked by firewall
   - Check DATABASE_URL format

2. **Authentication Failed**
   - Verify username/password in DATABASE_URL
   - For Docker: default is `postgres/password`
   - For local: use the password you set during installation

3. **Database Does Not Exist**
   ```sql
   -- Connect and create manually
   psql -U postgres
   CREATE DATABASE broskieshub_v3;
   ```

4. **Permission Denied**
   - Ensure PostgreSQL user has CREATE privileges
   - For Docker: postgres user has full privileges by default

### Docker Commands

```powershell
# Start stopped container
docker start broskieshub-postgres

# Stop container
docker stop broskieshub-postgres

# Remove container (data will be lost)
docker rm broskieshub-postgres

# View logs
docker logs broskieshub-postgres

# Connect to PostgreSQL shell
docker exec -it broskieshub-postgres psql -U postgres
```

## Production Considerations

### Security
- Change default password
- Use environment variables for credentials
- Enable SSL/TLS connections
- Configure firewall rules

### Performance
- Adjust `shared_buffers` and `work_mem`
- Configure connection limits
- Set up connection pooling
- Monitor query performance

### Backup
- Set up automated backups
- Test restore procedures
- Configure WAL archiving for point-in-time recovery

## Success Verification

After setup, you should see:

```
🔗 Testing PostgreSQL Integration with Database System
==================================================
📊 Database: PostgreSQL 15.x on x86_64-pc-linux-gnu...
💾 Saving V3 analysis data to PostgreSQL...
✅ V3 data saved successfully
✅ Profile retrieved successfully
   Username: raseen2305
   Overall Score: 87.5
   Primary Language: Python
   ...
🎉 PostgreSQL Database Integration Test PASSED!
```

---

**Status**: PostgreSQL-Only Implementation ✅
**Recommended**: Docker setup for development
**Production**: Local PostgreSQL installation with proper security