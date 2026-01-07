# PostgreSQL Setup Guide for BroskiesHub V3

## Step 1: Install PostgreSQL

### Option A: Official Installer (Recommended)

1. **Download PostgreSQL:**
   - Go to: https://www.postgresql.org/download/windows/
   - Download PostgreSQL 15.x or 16.x (latest stable)
   - Choose the Windows x86-64 installer

2. **Run the Installer:**
   - Run as Administrator
   - Follow the installation wizard
   - **Important Settings:**
     - Port: `5432` (default)
     - Superuser: `postgres`
     - Password: Choose a strong password and **remember it!**
     - Install pgAdmin 4 (GUI tool)
     - Install Stack Builder (optional)

3. **Verify Installation:**
   - PostgreSQL service should start automatically
   - You can check in Windows Services (services.msc)
   - Look for "postgresql-x64-15" or similar

### Option B: Using Chocolatey (Alternative)

If you have Chocolatey installed and running as Administrator:

```powershell
choco install postgresql --version=15.5 -y
```

## Step 2: Install Python Dependencies

The Python dependencies are already installed from the previous step. If you need to reinstall:

```bash
cd backend
pip install -r requirements_postgresql.txt
```

## Step 3: Run the Setup Script

Once PostgreSQL is installed and running:

```bash
cd backend
python setup_postgresql.py
```

This script will:
- Test PostgreSQL connection
- Create the `broskieshub_v3` database
- Update your `.env` file with database credentials
- Create the database schema (user_profiles table)
- Execute ranking views and functions SQL
- Test the complete setup

## Step 4: Verify Setup

```bash
cd backend
python check_db_status.py
```

This will show you:
- Database objects (tables, views)
- Database functions
- Table structure

## Step 5: Test JSONB Integration

```bash
cd backend
python database/tests/test_jsonb_integrity.py
```

This runs comprehensive tests for:
- JSONB structure preservation
- JSONB path queries
- GIN index functionality
- Data type preservation

## Troubleshooting

### PostgreSQL Service Not Running

1. **Check Windows Services:**
   - Press `Win + R`, type `services.msc`
   - Look for "postgresql-x64-15" or similar
   - Right-click → Start

2. **Command Line Check:**
   ```powershell
   Get-Service -Name "*postgres*"
   ```

3. **Manual Start:**
   ```powershell
   net start postgresql-x64-15
   ```

### Connection Issues

1. **Check PostgreSQL is listening:**
   ```powershell
   netstat -an | findstr :5432
   ```

2. **Check pg_hba.conf (if needed):**
   - Location: `C:\Program Files\PostgreSQL\15\data\pg_hba.conf`
   - Ensure local connections are allowed

3. **Check postgresql.conf:**
   - Location: `C:\Program Files\PostgreSQL\15\data\postgresql.conf`
   - Ensure `listen_addresses = 'localhost'`

### Password Issues

If you forgot the postgres password:

1. **Reset via Windows:**
   - Stop PostgreSQL service
   - Edit `pg_hba.conf` to use `trust` authentication temporarily
   - Start service, connect, change password
   - Restore `md5` authentication

### Port Conflicts

If port 5432 is in use:

1. **Check what's using the port:**
   ```powershell
   netstat -ano | findstr :5432
   ```

2. **Change PostgreSQL port:**
   - Edit `postgresql.conf`
   - Change `port = 5432` to another port
   - Update your `.env` file accordingly

## Environment Variables

After setup, your `.env` file should contain:

```env
# PostgreSQL Database Configuration
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/broskieshub_v3
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=your_password
DB_NAME=broskieshub_v3
ENCRYPTION_KEY=your_generated_encryption_key
```

## GUI Tools

### pgAdmin 4 (Installed with PostgreSQL)

1. **Access:** Start Menu → pgAdmin 4
2. **Connect:** Add server with your credentials
3. **Browse:** Explore databases, tables, run queries

### Alternative Tools

- **DBeaver:** Free universal database tool
- **DataGrip:** JetBrains database IDE (paid)
- **Azure Data Studio:** Microsoft's database tool

## Next Steps

Once PostgreSQL is set up:

1. **Test the connection:** `python check_db_status.py`
2. **Run JSONB tests:** `python database/tests/test_jsonb_integrity.py`
3. **Execute ranking views:** The setup script handles this automatically
4. **Start using the database:** Your V3 analysis can now save to PostgreSQL!

## Database Schema Overview

The setup creates:

- **user_profiles table:** 40+ columns for comprehensive user data
- **Ranking views:** Dynamic real-time rankings using window functions
- **PostgreSQL functions:** Optimized queries for recruiters and leaderboards
- **Indexes:** B-Tree and GIN indexes for performance
- **JSONB support:** Complete V3 analysis data storage

## Support

If you encounter issues:

1. Check the PostgreSQL logs: `C:\Program Files\PostgreSQL\15\data\log\`
2. Verify Windows Firewall isn't blocking port 5432
3. Ensure PostgreSQL service has proper permissions
4. Try connecting with pgAdmin first to isolate issues