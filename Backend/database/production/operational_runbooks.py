"""
Operational Runbooks and Procedures for BroskiesHub V3 Production
Task 10.1: Create operational runbooks and procedures
"""

import logging
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class IncidentSeverity(Enum):
    """Incident severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class RunbookCategory(Enum):
    """Runbook categories"""
    INCIDENT_RESPONSE = "incident_response"
    MAINTENANCE = "maintenance"
    DEPLOYMENT = "deployment"
    MONITORING = "monitoring"
    BACKUP_RECOVERY = "backup_recovery"

@dataclass
class RunbookStep:
    """Individual step in a runbook procedure"""
    step_number: int
    title: str
    description: str
    command: Optional[str] = None
    expected_output: Optional[str] = None
    troubleshooting: Optional[str] = None
    estimated_time_minutes: Optional[int] = None

@dataclass
class Runbook:
    """Complete operational runbook"""
    id: str
    title: str
    category: RunbookCategory
    severity: Optional[IncidentSeverity] = None
    description: str
    prerequisites: List[str] = None
    steps: List[RunbookStep] = None
    rollback_steps: List[RunbookStep] = None
    contacts: List[str] = None
    last_updated: str = None
    
    def __post_init__(self):
        if self.prerequisites is None:
            self.prerequisites = []
        if self.steps is None:
            self.steps = []
        if self.rollback_steps is None:
            self.rollback_steps = []
        if self.contacts is None:
            self.contacts = []
        if self.last_updated is None:
            self.last_updated = datetime.utcnow().isoformat()

class OperationalRunbooks:
    """Collection of operational runbooks for production database"""
    
    def __init__(self):
        self.runbooks = {}
        self._initialize_runbooks()
    
    def _initialize_runbooks(self):
        """Initialize all operational runbooks"""
        
        # Database Connection Issues
        self.runbooks["db_connection_failure"] = Runbook(
            id="db_connection_failure",
            title="Database Connection Failure Response",
            category=RunbookCategory.INCIDENT_RESPONSE,
            severity=IncidentSeverity.CRITICAL,
            description="Steps to diagnose and resolve database connection failures",
            prerequisites=[
                "Access to production environment",
                "Database credentials",
                "Monitoring dashboard access"
            ],
            steps=[
                RunbookStep(
                    step_number=1,
                    title="Verify Database Server Status",
                    description="Check if PostgreSQL server is running",
                    command="systemctl status postgresql",
                    expected_output="Active: active (running)",
                    troubleshooting="If not running: systemctl start postgresql",
                    estimated_time_minutes=2
                ),
                RunbookStep(
                    step_number=2,
                    title="Check Database Connectivity",
                    description="Test connection to database",
                    command="psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -c 'SELECT 1;'",
                    expected_output="1 row returned",
                    troubleshooting="Check network connectivity, firewall rules, and credentials",
                    estimated_time_minutes=3
                ),
                RunbookStep(
                    step_number=3,
                    title="Check Connection Pool Status",
                    description="Verify connection pool health via API",
                    command="curl -s http://localhost:8000/api/v3/database/pool/status",
                    expected_output="JSON with pool metrics",
                    troubleshooting="If pool exhausted, restart application or increase pool size",
                    estimated_time_minutes=2
                ),
                RunbookStep(
                    step_number=4,
                    title="Review Database Logs",
                    description="Check PostgreSQL logs for errors",
                    command="tail -n 100 /var/log/postgresql/postgresql-*.log",
                    troubleshooting="Look for connection errors, authentication failures, or resource issues",
                    estimated_time_minutes=5
                ),
                RunbookStep(
                    step_number=5,
                    title="Restart Application Services",
                    description="Restart application if connection pool issues persist",
                    command="systemctl restart broskieshub-api",
                    troubleshooting="Monitor logs during restart for any startup errors",
                    estimated_time_minutes=3
                )
            ],
            contacts=["database-admin@broskieshub.com", "devops-team@broskieshub.com"]
        )
        
        # High Database Load
        self.runbooks["high_database_load"] = Runbook(
            id="high_database_load",
            title="High Database Load Response",
            category=RunbookCategory.INCIDENT_RESPONSE,
            severity=IncidentSeverity.HIGH,
            description="Steps to handle high database load and performance issues",
            prerequisites=[
                "Access to monitoring dashboard",
                "Database admin privileges"
            ],
            steps=[
                RunbookStep(
                    step_number=1,
                    title="Identify Slow Queries",
                    description="Check for slow-running queries",
                    command="curl -s http://localhost:8000/api/v3/database/performance/slow-queries",
                    troubleshooting="Look for queries taking >1000ms",
                    estimated_time_minutes=3
                ),
                RunbookStep(
                    step_number=2,
                    title="Check Connection Pool Utilization",
                    description="Verify connection pool isn't exhausted",
                    command="curl -s http://localhost:8000/api/v3/database/pool/statistics",
                    troubleshooting="If >90% utilization, consider increasing pool size",
                    estimated_time_minutes=2
                ),
                RunbookStep(
                    step_number=3,
                    title="Review Active Connections",
                    description="Check current database connections",
                    command="psql -c \"SELECT count(*) FROM pg_stat_activity WHERE state = 'active';\"",
                    troubleshooting="If too many active connections, identify and terminate long-running queries",
                    estimated_time_minutes=3
                ),
                RunbookStep(
                    step_number=4,
                    title="Enable Query Caching",
                    description="Ensure Redis cache is operational",
                    command="curl -s http://localhost:8000/api/v3/database/cache/status",
                    troubleshooting="If cache down, restart Redis service",
                    estimated_time_minutes=2
                ),
                RunbookStep(
                    step_number=5,
                    title="Run Emergency Maintenance",
                    description="Execute VACUUM ANALYZE if needed",
                    command="curl -X POST http://localhost:8000/api/v3/database/maintenance/vacuum",
                    troubleshooting="Only run during low traffic periods",
                    estimated_time_minutes=10
                )
            ],
            contacts=["database-admin@broskieshub.com", "performance-team@broskieshub.com"]
        )
        
        # Cache System Failure
        self.runbooks["cache_system_failure"] = Runbook(
            id="cache_system_failure",
            title="Redis Cache System Failure",
            category=RunbookCategory.INCIDENT_RESPONSE,
            severity=IncidentSeverity.MEDIUM,
            description="Steps to handle Redis cache system failures",
            steps=[
                RunbookStep(
                    step_number=1,
                    title="Check Redis Service Status",
                    description="Verify Redis server is running",
                    command="systemctl status redis",
                    troubleshooting="If not running: systemctl start redis",
                    estimated_time_minutes=2
                ),
                RunbookStep(
                    step_number=2,
                    title="Test Redis Connectivity",
                    description="Test connection to Redis",
                    command="redis-cli ping",
                    expected_output="PONG",
                    troubleshooting="Check Redis configuration and network connectivity",
                    estimated_time_minutes=2
                ),
                RunbookStep(
                    step_number=3,
                    title="Check Cache Statistics",
                    description="Review cache performance metrics",
                    command="curl -s http://localhost:8000/api/v3/database/cache/stats",
                    troubleshooting="Look for connection errors or high miss rates",
                    estimated_time_minutes=3
                ),
                RunbookStep(
                    step_number=4,
                    title="Clear Cache if Corrupted",
                    description="Clear cache if data corruption suspected",
                    command="curl -X DELETE http://localhost:8000/api/v3/database/cache/clear",
                    troubleshooting="This will cause temporary performance impact",
                    estimated_time_minutes=1
                ),
                RunbookStep(
                    step_number=5,
                    title="Warm Up Cache",
                    description="Pre-populate cache with frequently accessed data",
                    command="curl -X POST http://localhost:8000/api/v3/database/cache/warmup",
                    estimated_time_minutes=5
                )
            ]
        )
        
        # Database Maintenance
        self.runbooks["scheduled_maintenance"] = Runbook(
            id="scheduled_maintenance",
            title="Scheduled Database Maintenance",
            category=RunbookCategory.MAINTENANCE,
            description="Steps for performing scheduled database maintenance",
            prerequisites=[
                "Maintenance window scheduled",
                "Backup completed",
                "Stakeholders notified"
            ],
            steps=[
                RunbookStep(
                    step_number=1,
                    title="Pre-Maintenance Health Check",
                    description="Verify system health before maintenance",
                    command="curl -s http://localhost:8000/api/v3/database/health",
                    estimated_time_minutes=2
                ),
                RunbookStep(
                    step_number=2,
                    title="Check Table Bloat",
                    description="Assess table bloat levels",
                    command="curl -s http://localhost:8000/api/v3/database/maintenance/bloat-check",
                    estimated_time_minutes=3
                ),
                RunbookStep(
                    step_number=3,
                    title="Run Full Maintenance",
                    description="Execute comprehensive maintenance routine",
                    command="curl -X POST http://localhost:8000/api/v3/database/maintenance/full-maintenance",
                    estimated_time_minutes=30
                ),
                RunbookStep(
                    step_number=4,
                    title="Update Statistics",
                    description="Refresh database statistics",
                    command="curl -X POST http://localhost:8000/api/v3/database/maintenance/analyze",
                    estimated_time_minutes=5
                ),
                RunbookStep(
                    step_number=5,
                    title="Post-Maintenance Verification",
                    description="Verify system health after maintenance",
                    command="curl -s http://localhost:8000/api/v3/database/health",
                    estimated_time_minutes=3
                )
            ]
        )
        
        # Production Deployment
        self.runbooks["production_deployment"] = Runbook(
            id="production_deployment",
            title="Production Database Deployment",
            category=RunbookCategory.DEPLOYMENT,
            description="Steps for deploying database changes to production",
            prerequisites=[
                "Changes tested in staging",
                "Database backup completed",
                "Deployment window scheduled"
            ],
            steps=[
                RunbookStep(
                    step_number=1,
                    title="Pre-Deployment Backup",
                    description="Create full database backup",
                    command="pg_dump -h $DB_HOST -U $DB_USER -d $DB_NAME -f backup_$(date +%Y%m%d_%H%M%S).sql",
                    estimated_time_minutes=10
                ),
                RunbookStep(
                    step_number=2,
                    title="Stop Application Services",
                    description="Gracefully stop application to prevent data corruption",
                    command="systemctl stop broskieshub-api",
                    estimated_time_minutes=2
                ),
                RunbookStep(
                    step_number=3,
                    title="Apply Database Migrations",
                    description="Run database schema migrations",
                    command="alembic upgrade head",
                    estimated_time_minutes=5
                ),
                RunbookStep(
                    step_number=4,
                    title="Verify Schema Changes",
                    description="Confirm schema changes applied correctly",
                    command="psql -c '\\d user_profiles'",
                    estimated_time_minutes=2
                ),
                RunbookStep(
                    step_number=5,
                    title="Start Application Services",
                    description="Restart application services",
                    command="systemctl start broskieshub-api",
                    estimated_time_minutes=3
                ),
                RunbookStep(
                    step_number=6,
                    title="Post-Deployment Testing",
                    description="Run smoke tests to verify deployment",
                    command="curl -s http://localhost:8000/api/v3/database/health",
                    estimated_time_minutes=5
                )
            ],
            rollback_steps=[
                RunbookStep(
                    step_number=1,
                    title="Stop Application",
                    description="Stop application services",
                    command="systemctl stop broskieshub-api"
                ),
                RunbookStep(
                    step_number=2,
                    title="Restore Database",
                    description="Restore from backup",
                    command="psql -h $DB_HOST -U $DB_USER -d $DB_NAME < backup_file.sql"
                ),
                RunbookStep(
                    step_number=3,
                    title="Restart Application",
                    description="Restart with previous version",
                    command="systemctl start broskieshub-api"
                )
            ]
        )
        
        # Monitoring Setup
        self.runbooks["monitoring_setup"] = Runbook(
            id="monitoring_setup",
            title="Production Monitoring Setup",
            category=RunbookCategory.MONITORING,
            description="Steps to set up comprehensive production monitoring",
            steps=[
                RunbookStep(
                    step_number=1,
                    title="Configure Health Check Endpoints",
                    description="Set up automated health checking",
                    command="curl -s http://localhost:8000/api/v3/database/health",
                    estimated_time_minutes=5
                ),
                RunbookStep(
                    step_number=2,
                    title="Set Up Performance Monitoring",
                    description="Configure query performance tracking",
                    command="curl -s http://localhost:8000/api/v3/database/performance/metrics",
                    estimated_time_minutes=10
                ),
                RunbookStep(
                    step_number=3,
                    title="Configure Alerting Rules",
                    description="Set up alerts for critical metrics",
                    estimated_time_minutes=15
                ),
                RunbookStep(
                    step_number=4,
                    title="Test Alert Notifications",
                    description="Verify alert notifications are working",
                    estimated_time_minutes=10
                )
            ]
        )
    
    def get_runbook(self, runbook_id: str) -> Optional[Runbook]:
        """Get a specific runbook by ID"""
        return self.runbooks.get(runbook_id)
    
    def get_runbooks_by_category(self, category: RunbookCategory) -> List[Runbook]:
        """Get all runbooks in a specific category"""
        return [runbook for runbook in self.runbooks.values() if runbook.category == category]
    
    def get_runbooks_by_severity(self, severity: IncidentSeverity) -> List[Runbook]:
        """Get all runbooks for a specific severity level"""
        return [runbook for runbook in self.runbooks.values() if runbook.severity == severity]
    
    def list_all_runbooks(self) -> List[Dict[str, Any]]:
        """Get summary of all available runbooks"""
        return [
            {
                'id': runbook.id,
                'title': runbook.title,
                'category': runbook.category.value,
                'severity': runbook.severity.value if runbook.severity else None,
                'description': runbook.description,
                'steps_count': len(runbook.steps),
                'last_updated': runbook.last_updated
            }
            for runbook in self.runbooks.values()
        ]
    
    def export_runbook(self, runbook_id: str, format: str = 'json') -> str:
        """Export a runbook in the specified format"""
        runbook = self.get_runbook(runbook_id)
        if not runbook:
            raise ValueError(f"Runbook {runbook_id} not found")
        
        if format.lower() == 'json':
            return json.dumps(runbook.__dict__, indent=2, default=str)
        elif format.lower() == 'markdown':
            return self._export_runbook_markdown(runbook)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def _export_runbook_markdown(self, runbook: Runbook) -> str:
        """Export runbook as Markdown"""
        md_lines = [
            f"# {runbook.title}",
            "",
            f"**ID:** {runbook.id}",
            f"**Category:** {runbook.category.value}",
            f"**Severity:** {runbook.severity.value if runbook.severity else 'N/A'}",
            f"**Last Updated:** {runbook.last_updated}",
            "",
            "## Description",
            runbook.description,
            ""
        ]
        
        if runbook.prerequisites:
            md_lines.extend([
                "## Prerequisites",
                ""
            ])
            for prereq in runbook.prerequisites:
                md_lines.append(f"- {prereq}")
            md_lines.append("")
        
        if runbook.steps:
            md_lines.extend([
                "## Steps",
                ""
            ])
            for step in runbook.steps:
                md_lines.extend([
                    f"### {step.step_number}. {step.title}",
                    "",
                    step.description,
                    ""
                ])
                
                if step.command:
                    md_lines.extend([
                        "**Command:**",
                        f"```bash",
                        step.command,
                        "```",
                        ""
                    ])
                
                if step.expected_output:
                    md_lines.extend([
                        f"**Expected Output:** {step.expected_output}",
                        ""
                    ])
                
                if step.troubleshooting:
                    md_lines.extend([
                        f"**Troubleshooting:** {step.troubleshooting}",
                        ""
                    ])
                
                if step.estimated_time_minutes:
                    md_lines.extend([
                        f"**Estimated Time:** {step.estimated_time_minutes} minutes",
                        ""
                    ])
        
        if runbook.rollback_steps:
            md_lines.extend([
                "## Rollback Steps",
                ""
            ])
            for step in runbook.rollback_steps:
                md_lines.extend([
                    f"### {step.step_number}. {step.title}",
                    step.description,
                    ""
                ])
                if step.command:
                    md_lines.extend([
                        f"```bash",
                        step.command,
                        "```",
                        ""
                    ])
        
        if runbook.contacts:
            md_lines.extend([
                "## Contacts",
                ""
            ])
            for contact in runbook.contacts:
                md_lines.append(f"- {contact}")
        
        return "\n".join(md_lines)

class OperationalProcedures:
    """Standard operational procedures for production database"""
    
    @staticmethod
    def get_emergency_contacts() -> Dict[str, Any]:
        """Get emergency contact information"""
        return {
            'database_admin': {
                'email': 'database-admin@broskieshub.com',
                'phone': '+1-XXX-XXX-XXXX',
                'role': 'Database Administrator',
                'escalation_level': 1
            },
            'devops_team': {
                'email': 'devops-team@broskieshub.com',
                'phone': '+1-XXX-XXX-XXXX',
                'role': 'DevOps Team',
                'escalation_level': 1
            },
            'engineering_manager': {
                'email': 'engineering-manager@broskieshub.com',
                'phone': '+1-XXX-XXX-XXXX',
                'role': 'Engineering Manager',
                'escalation_level': 2
            },
            'cto': {
                'email': 'cto@broskieshub.com',
                'phone': '+1-XXX-XXX-XXXX',
                'role': 'Chief Technology Officer',
                'escalation_level': 3
            }
        }
    
    @staticmethod
    def get_maintenance_windows() -> Dict[str, Any]:
        """Get standard maintenance windows"""
        return {
            'daily_maintenance': {
                'start_time': '02:00 UTC',
                'end_time': '05:00 UTC',
                'description': 'Daily automated maintenance window',
                'operations': ['VACUUM ANALYZE', 'Statistics Update', 'Log Cleanup']
            },
            'weekly_maintenance': {
                'day': 'Sunday',
                'start_time': '03:00 UTC',
                'end_time': '06:00 UTC',
                'description': 'Weekly maintenance window for larger operations',
                'operations': ['REINDEX', 'Full VACUUM', 'Backup Verification']
            },
            'monthly_maintenance': {
                'day': 'First Sunday of month',
                'start_time': '02:00 UTC',
                'end_time': '08:00 UTC',
                'description': 'Monthly maintenance for major operations',
                'operations': ['Full Database Maintenance', 'Performance Tuning', 'Capacity Planning']
            }
        }
    
    @staticmethod
    def get_sla_targets() -> Dict[str, Any]:
        """Get SLA targets for production database"""
        return {
            'availability': {
                'target': '99.9%',
                'measurement_period': 'monthly',
                'downtime_budget_minutes': 43.2  # per month
            },
            'performance': {
                'query_response_time_p95': '100ms',
                'query_response_time_p99': '500ms',
                'connection_establishment': '50ms'
            },
            'recovery': {
                'rto': '4 hours',  # Recovery Time Objective
                'rpo': '1 hour'    # Recovery Point Objective
            }
        }

# Global instances
_operational_runbooks = None
_operational_procedures = None

def get_operational_runbooks() -> OperationalRunbooks:
    """Get operational runbooks instance"""
    global _operational_runbooks
    if _operational_runbooks is None:
        _operational_runbooks = OperationalRunbooks()
    return _operational_runbooks

def get_operational_procedures() -> OperationalProcedures:
    """Get operational procedures instance"""
    global _operational_procedures
    if _operational_procedures is None:
        _operational_procedures = OperationalProcedures()
    return _operational_procedures