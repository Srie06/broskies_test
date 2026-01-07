# BroskiesHub V3 - Production Operations Runbook

## Overview

This runbook provides comprehensive operational procedures for managing the BroskiesHub V3 PostgreSQL database system in production.

**System Components:**
- PostgreSQL Database with JSONB storage
- Redis Caching Layer
- Automated Maintenance System
- Performance Monitoring
- Connection Pool Management
- Health Check System

---

## Quick Reference

### Emergency Contacts
- **Database Team Lead:** [Your Name]
- **DevOps Team:** [DevOps Contact]
- **On-Call Engineer:** [On-Call Contact]

### Critical Endpoints
- **Health Check:** `GET /health`
- **Detailed Status:** `GET /health/detailed`
- **Database Stats:** `GET /api/v3/database/stats`
- **Performance Metrics:** `GET /api/v3/database/performance/metrics`

### Key Metrics Thresholds
- **Database Response Time:** < 100ms (Warning: > 500ms, Critical: > 1000ms)
- **Connection Pool Utilization:** < 75% (Warning: > 75%, Critical: > 90%)
- **Cache Hit Rate:** > 70% (Warning: < 50%, Critical: < 30%)
- **Slow Query Rate:** < 5% (Warning: > 5%, Critical: > 10%)

---

## Deployment Procedures

### Initial Production Deployment

#### 1. Environment Setup

```bash
# Set required environment variables
export POSTGRES_HOST="your-postgres-host"
export POSTGRES_PORT="5432"
export POSTGRES_DB="broskieshub_v3"
export POSTGRES_USER="broskieshub_user"
export POSTGRES_PASSWORD="secure-password"
export POSTGRES_SSL_MODE="require"

# Optional: Redis configuration
export REDIS_URL="redis://your-redis-host:6379/0"
export ENABLE_CACHING="true"

# Optional: Maintenance configuration
export ENABLE_AUTO_MAINTENANCE="true"
export MAINTENANCE_WINDOW_START="2"
export MAINTENANCE_WINDOW_END="5"
```

#### 2. Database Initialization

```python
# Run database setup
from database.production.production_config import validate_production_environment, create_production_services

# Validate environment
if not validate_production_environment():
    raise Exception("Production environment validation failed")

# Create services
services = create_production_services()
db_service = services['database_service']
scheduler = services['maintenance_scheduler']
```

#### 3. Health Check Verification

```bash
# Test health endpoints
curl -f http://localhost:8000/health || exit 1
curl -f http://localhost:8000/health/liveness || exit 1
curl -f http://localhost:8000/health/readiness || exit 1
```

### Application Updates

#### Rolling Update Procedure

1. **Pre-deployment Checks**
   ```bash
   # Check system health
   curl -s http://localhost:8000/health/detailed | jq '.overall_status'
   
   # Verify database connectivity
   curl -s http://localhost:8000/api/v3/database/health | jq '.status'
   ```

2. **Deployment Steps**
   ```bash
   # 1. Deploy new version to staging
   # 2. Run integration tests
   # 3. Deploy to production with zero-downtime
   # 4. Verify health checks pass
   # 5. Monitor for 15 minutes
   ```

3. **Post-deployment Verification**
   ```bash
   # Check all systems healthy
   curl -s http://localhost:8000/health | jq '.overall_status'
   
   # Verify performance metrics
   curl -s http://localhost:8000/api/v3/database/performance/metrics
   ```

---

## Monitoring and Alerting

### Key Metrics to Monitor

#### Database Metrics
- **Connection Count:** Current active connections
- **Query Response Time:** Average and P95 response times
- **Slow Query Count:** Number of queries > 100ms
- **Database Size:** Total database size and growth rate
- **Index Usage:** Index hit ratio and unused indexes

#### Cache Metrics
- **Hit Rate:** Percentage of cache hits
- **Memory Usage:** Redis memory consumption
- **Connection Count:** Active Redis connections
- **Eviction Rate:** Cache key evictions per second

#### System Metrics
- **CPU Usage:** Database server CPU utilization
- **Memory Usage:** Available memory and swap usage
- **Disk I/O:** Read/write operations per second
- **Network I/O:** Network traffic patterns

### Alert Thresholds

#### Critical Alerts (Immediate Response Required)
- Database connection failures
- Connection pool exhaustion (> 90% utilization)
- Average query time > 1000ms
- Cache system completely down
- Disk space < 10% free

#### Warning Alerts (Response Within 1 Hour)
- Connection pool utilization > 75%
- Average query time > 500ms
- Cache hit rate < 50%
- Slow query rate > 5%
- Disk space < 20% free

#### Info Alerts (Response Within 24 Hours)
- Maintenance operations completed
- Performance degradation trends
- Unusual query patterns
- Cache performance changes

---

## Troubleshooting Guide

### Database Connection Issues

#### Symptoms
- Health checks failing
- Application connection timeouts
- "Connection refused" errors

#### Diagnosis Steps
```bash
# 1. Check database service status
systemctl status postgresql

# 2. Test direct connection
psql -h $POSTGRES_HOST -p $POSTGRES_PORT -U $POSTGRES_USER -d $POSTGRES_DB

# 3. Check connection pool status
curl -s http://localhost:8000/api/v3/database/pool/status | jq '.'

# 4. Review database logs
tail -f /var/log/postgresql/postgresql.log
```

#### Resolution Steps
1. **Service Down:** Restart PostgreSQL service
2. **Connection Limit:** Increase max_connections in postgresql.conf
3. **Pool Exhaustion:** Restart application or increase pool size
4. **Network Issues:** Check firewall rules and network connectivity

### Performance Issues

#### Symptoms
- Slow query response times
- High CPU usage on database server
- Application timeouts

#### Diagnosis Steps
```bash
# 1. Check current performance metrics
curl -s http://localhost:8000/api/v3/database/performance/metrics | jq '.'

# 2. Identify slow queries
curl -s http://localhost:8000/api/v3/database/performance/slow-queries | jq '.'

# 3. Check database statistics
curl -s http://localhost:8000/api/v3/database/stats | jq '.'

# 4. Analyze query plans
# Connect to database and run EXPLAIN ANALYZE on slow queries
```

#### Resolution Steps
1. **Slow Queries:** Optimize queries or add indexes
2. **High Load:** Scale database resources or add read replicas
3. **Lock Contention:** Identify and resolve blocking queries
4. **Statistics Outdated:** Run manual ANALYZE on affected tables

### Cache Issues

#### Symptoms
- Low cache hit rates
- Redis connection errors
- Increased database load

#### Diagnosis Steps
```bash
# 1. Check cache status
curl -s http://localhost:8000/api/v3/database/cache/status | jq '.'

# 2. Review cache statistics
curl -s http://localhost:8000/api/v3/database/cache/stats | jq '.'

# 3. Test Redis connectivity
redis-cli -u $REDIS_URL ping
```

#### Resolution Steps
1. **Redis Down:** Restart Redis service
2. **Memory Issues:** Increase Redis memory or adjust eviction policy
3. **Network Issues:** Check Redis network configuration
4. **Low Hit Rate:** Review cache TTL settings and invalidation logic

### Maintenance Issues

#### Symptoms
- Maintenance operations failing
- High table bloat
- Performance degradation

#### Diagnosis Steps
```bash
# 1. Check maintenance status
curl -s http://localhost:8000/api/v3/database/maintenance/status | jq '.'

# 2. Review maintenance history
curl -s http://localhost:8000/api/v3/database/maintenance/history | jq '.'

# 3. Check table bloat
curl -s http://localhost:8000/api/v3/database/maintenance/bloat-check | jq '.'
```

#### Resolution Steps
1. **Failed Operations:** Check logs and retry manually
2. **High Bloat:** Run manual VACUUM FULL during maintenance window
3. **Scheduler Issues:** Restart maintenance scheduler
4. **Lock Conflicts:** Adjust maintenance timing to avoid conflicts

---

## Maintenance Procedures

### Scheduled Maintenance

#### Weekly Maintenance (Sundays 2-5 AM UTC)
1. **Automated Tasks:**
   - VACUUM ANALYZE on all tables
   - REINDEX on bloated indexes
   - Update table statistics
   - Clean up old audit logs

2. **Manual Verification:**
   ```bash
   # Check maintenance completion
   curl -s http://localhost:8000/api/v3/database/maintenance/history | jq '.[-1]'
   
   # Verify system health
   curl -s http://localhost:8000/health | jq '.overall_status'
   ```

#### Monthly Maintenance (First Sunday 3-6 AM UTC)
1. **Deep Maintenance:**
   - Full database backup verification
   - Index usage analysis
   - Performance trend review
   - Capacity planning assessment

2. **Documentation Updates:**
   - Update runbook with new procedures
   - Review and update alert thresholds
   - Update emergency contact information

### Emergency Maintenance

#### Database Recovery
```bash
# 1. Stop application traffic
# 2. Create emergency backup
pg_dump -h $POSTGRES_HOST -U $POSTGRES_USER -d $POSTGRES_DB > emergency_backup.sql

# 3. Perform recovery operations
# 4. Verify data integrity
# 5. Restart application traffic
# 6. Monitor system health
```

#### Cache Rebuild
```bash
# 1. Clear all cache
curl -X DELETE http://localhost:8000/api/v3/database/cache/clear

# 2. Warm up critical cache entries
curl -X POST http://localhost:8000/api/v3/database/cache/warmup

# 3. Monitor cache performance
curl -s http://localhost:8000/api/v3/database/cache/stats | jq '.hit_rate_percent'
```

---

## Backup and Recovery

### Backup Procedures

#### Daily Automated Backups
- **Schedule:** 1:00 AM UTC daily
- **Retention:** 7 daily, 4 weekly, 12 monthly
- **Location:** `/var/backups/broskieshub/`
- **Format:** Custom PostgreSQL format with compression

#### Manual Backup
```bash
# Create manual backup
pg_dump -h $POSTGRES_HOST -U $POSTGRES_USER -d $POSTGRES_DB \
  -Fc -f "manual_backup_$(date +%Y%m%d_%H%M%S).dump"

# Verify backup integrity
pg_restore --list manual_backup_*.dump | head -20
```

### Recovery Procedures

#### Point-in-Time Recovery
```bash
# 1. Stop application
# 2. Restore base backup
pg_restore -h $POSTGRES_HOST -U $POSTGRES_USER -d $POSTGRES_DB_RESTORE backup.dump

# 3. Apply WAL files up to recovery point
# 4. Verify data integrity
# 5. Switch application to restored database
```

#### Partial Recovery
```bash
# Restore specific tables
pg_restore -h $POSTGRES_HOST -U $POSTGRES_USER -d $POSTGRES_DB \
  --table=user_profiles backup.dump
```

---

## Performance Optimization

### Query Optimization

#### Identifying Slow Queries
```sql
-- Find slowest queries
SELECT query, mean_time, calls, total_time
FROM pg_stat_statements
ORDER BY mean_time DESC
LIMIT 10;
```

#### Index Optimization
```sql
-- Find unused indexes
SELECT schemaname, tablename, indexname, idx_scan
FROM pg_stat_user_indexes
WHERE idx_scan = 0;

-- Find missing indexes
SELECT schemaname, tablename, seq_scan, seq_tup_read
FROM pg_stat_user_tables
WHERE seq_scan > 1000 AND seq_tup_read > 10000;
```

### Connection Pool Tuning

#### Optimal Settings
- **pool_size:** 20 (adjust based on concurrent users)
- **max_overflow:** 30 (50% of pool_size)
- **pool_recycle:** 3600 seconds
- **pool_pre_ping:** true

#### Monitoring Pool Health
```bash
# Check pool utilization
curl -s http://localhost:8000/api/v3/database/pool/status | \
  jq '.checked_out / .pool_size * 100'

# Monitor pool events
curl -s http://localhost:8000/api/v3/database/pool/statistics
```

---

## Security Procedures

### Access Control

#### Database User Management
```sql
-- Create application user
CREATE USER broskieshub_app WITH PASSWORD 'secure_password';
GRANT CONNECT ON DATABASE broskieshub_v3 TO broskieshub_app;
GRANT USAGE ON SCHEMA public TO broskieshub_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO broskieshub_app;

-- Create read-only user for reporting
CREATE USER broskieshub_readonly WITH PASSWORD 'readonly_password';
GRANT CONNECT ON DATABASE broskieshub_v3 TO broskieshub_readonly;
GRANT USAGE ON SCHEMA public TO broskieshub_readonly;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO broskieshub_readonly;
```

#### SSL Configuration
```bash
# Verify SSL connection
psql "host=$POSTGRES_HOST port=$POSTGRES_PORT dbname=$POSTGRES_DB user=$POSTGRES_USER sslmode=require"

# Check SSL status
SELECT ssl, client_addr FROM pg_stat_ssl JOIN pg_stat_activity USING (pid);
```

### Audit and Compliance

#### Audit Log Review
```bash
# Review recent audit logs
curl -s http://localhost:8000/api/v3/database/maintenance/history | \
  jq '.[] | select(.operation == "cleanup_audit_logs")'
```

#### Security Monitoring
- Monitor failed login attempts
- Track privilege escalations
- Review data access patterns
- Audit configuration changes

---

## Disaster Recovery

### Recovery Time Objectives (RTO)
- **Database Restore:** 4 hours maximum
- **Cache Rebuild:** 30 minutes maximum
- **Full System Recovery:** 6 hours maximum

### Recovery Point Objectives (RPO)
- **Data Loss Tolerance:** 1 hour maximum
- **Backup Frequency:** Every 6 hours
- **WAL Archive Frequency:** Continuous

### Disaster Scenarios

#### Complete Database Loss
1. **Immediate Actions:**
   - Activate disaster recovery team
   - Notify stakeholders
   - Begin recovery procedures

2. **Recovery Steps:**
   - Provision new database server
   - Restore latest backup
   - Apply WAL files
   - Verify data integrity
   - Update DNS/load balancer
   - Resume application traffic

#### Data Center Outage
1. **Failover to Secondary Region:**
   - Activate standby database
   - Update application configuration
   - Redirect traffic
   - Monitor system health

2. **Post-Recovery:**
   - Sync data when primary recovers
   - Plan failback procedure
   - Update documentation

---

## Contact Information

### Escalation Matrix

#### Level 1: Application Issues
- **Response Time:** 15 minutes
- **Contact:** On-call engineer
- **Scope:** Application errors, minor performance issues

#### Level 2: Database Issues
- **Response Time:** 30 minutes
- **Contact:** Database team lead
- **Scope:** Database connectivity, moderate performance issues

#### Level 3: Critical System Failure
- **Response Time:** Immediate
- **Contact:** Senior engineering manager
- **Scope:** Complete system outage, data corruption

### External Contacts
- **Cloud Provider Support:** [Support Contact]
- **Database Vendor Support:** [Vendor Contact]
- **Network Operations Center:** [NOC Contact]

---

## Appendix

### Useful Commands

#### Database Administration
```bash
# Connect to database
psql -h $POSTGRES_HOST -p $POSTGRES_PORT -U $POSTGRES_USER -d $POSTGRES_DB

# Check database size
SELECT pg_size_pretty(pg_database_size('broskieshub_v3'));

# Check table sizes
SELECT schemaname, tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename))
FROM pg_tables WHERE schemaname = 'public' ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

#### System Monitoring
```bash
# Check system resources
top -p $(pgrep postgres)
iostat -x 1
free -h

# Monitor network connections
netstat -an | grep :5432
ss -tuln | grep :5432
```

### Configuration Files

#### PostgreSQL Configuration
```ini
# postgresql.conf key settings
max_connections = 200
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 4MB
maintenance_work_mem = 64MB
checkpoint_completion_target = 0.9
wal_buffers = 16MB
default_statistics_target = 100
```

#### Application Configuration
```env
# Production environment variables
POSTGRES_HOST=prod-db.example.com
POSTGRES_PORT=5432
POSTGRES_DB=broskieshub_v3
POSTGRES_SSL_MODE=require
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=30
ENABLE_QUERY_MONITORING=true
ENABLE_AUTO_MAINTENANCE=true
REDIS_URL=redis://prod-redis.example.com:6379/0
```

---

**Document Version:** 1.0  
**Last Updated:** December 21, 2025  
**Next Review:** January 21, 2026