"""
Query Plan Analysis System for BroskiesHub V3
Phase 6.1: Implements EXPLAIN ANALYZE functionality and query optimization suggestions
"""

import logging
import re
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from sqlalchemy import text
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

@dataclass
class QueryPlan:
    """Query execution plan data structure"""
    query: str
    plan_text: str
    execution_time: float
    planning_time: float
    total_cost: float
    rows_estimate: int
    actual_rows: Optional[int] = None
    node_type: Optional[str] = None
    index_usage: List[str] = None
    warnings: List[str] = None
    suggestions: List[str] = None
    
    def __post_init__(self):
        if self.index_usage is None:
            self.index_usage = []
        if self.warnings is None:
            self.warnings = []
        if self.suggestions is None:
            self.suggestions = []

class QueryPlanAnalyzer:
    """
    Analyzes PostgreSQL query execution plans and provides optimization suggestions
    Phase 6.1: Implement query plan analysis using EXPLAIN ANALYZE
    """
    
    def __init__(self, session_factory):
        self.session_factory = session_factory
        self.plan_cache: Dict[str, QueryPlan] = {}
        
        # Performance thresholds
        self.thresholds = {
            'slow_query_ms': 100,
            'high_cost': 1000,
            'seq_scan_rows': 1000,
            'nested_loop_rows': 10000
        }
        
        logger.info("🔍 Query Plan Analyzer initialized")
    
    def analyze_query(self, query: str, parameters: Optional[Dict] = None) -> QueryPlan:
        """
        Analyze query execution plan using EXPLAIN ANALYZE
        Phase 6.1: Core query plan analysis functionality
        """
        try:
            with self.session_factory() as session:
                # Prepare the EXPLAIN ANALYZE query
                explain_query = f"EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) {query}"
                
                # Execute with parameters if provided
                if parameters:
                    result = session.execute(text(explain_query), parameters)
                else:
                    result = session.execute(text(explain_query))
                
                plan_data = result.fetchone()[0]
                
                # Parse the JSON plan
                if isinstance(plan_data, list) and len(plan_data) > 0:
                    plan_info = plan_data[0]
                else:
                    plan_info = plan_data
                
                # Extract plan details
                execution_time = plan_info.get('Execution Time', 0.0)
                planning_time = plan_info.get('Planning Time', 0.0)
                
                plan_node = plan_info.get('Plan', {})
                total_cost = plan_node.get('Total Cost', 0.0)
                rows_estimate = plan_node.get('Plan Rows', 0)
                actual_rows = plan_node.get('Actual Rows', None)
                node_type = plan_node.get('Node Type', 'Unknown')
                
                # Create query plan object
                query_plan = QueryPlan(
                    query=query[:500],  # Truncate long queries
                    plan_text=str(plan_info),
                    execution_time=execution_time,
                    planning_time=planning_time,
                    total_cost=total_cost,
                    rows_estimate=rows_estimate,
                    actual_rows=actual_rows,
                    node_type=node_type
                )
                
                # Analyze the plan for issues and suggestions
                self._analyze_plan_performance(query_plan, plan_info)
                
                return query_plan
                
        except Exception as e:
            logger.error(f"❌ Query plan analysis failed: {str(e)}")
            # Return a basic plan with error info
            return QueryPlan(
                query=query[:500],
                plan_text=f"Analysis failed: {str(e)}",
                execution_time=0.0,
                planning_time=0.0,
                total_cost=0.0,
                rows_estimate=0,
                warnings=[f"Plan analysis failed: {str(e)}"]
            )
    
    def _analyze_plan_performance(self, query_plan: QueryPlan, plan_info: Dict):
        """Analyze query plan for performance issues and generate suggestions"""
        
        # Check execution time
        if query_plan.execution_time > self.thresholds['slow_query_ms']:
            query_plan.warnings.append(
                f"Slow query: {query_plan.execution_time:.1f}ms execution time"
            )
        
        # Check cost
        if query_plan.total_cost > self.thresholds['high_cost']:
            query_plan.warnings.append(
                f"High cost query: {query_plan.total_cost:.1f} cost units"
            )
        
        # Analyze plan nodes recursively
        if 'Plan' in plan_info:
            self._analyze_plan_node(query_plan, plan_info['Plan'])
    
    def _analyze_plan_node(self, query_plan: QueryPlan, node: Dict):
        """Recursively analyze plan nodes for optimization opportunities"""
        node_type = node.get('Node Type', '')
        
        # Check for sequential scans on large tables
        if node_type == 'Seq Scan':
            actual_rows = node.get('Actual Rows', 0)
            if actual_rows > self.thresholds['seq_scan_rows']:
                relation_name = node.get('Relation Name', 'unknown')
                query_plan.warnings.append(
                    f"Sequential scan on large table '{relation_name}' ({actual_rows} rows)"
                )
                query_plan.suggestions.append(
                    f"Consider adding an index on table '{relation_name}' for the WHERE conditions"
                )
        
        # Check for nested loops with high row counts
        elif node_type == 'Nested Loop':
            actual_rows = node.get('Actual Rows', 0)
            if actual_rows > self.thresholds['nested_loop_rows']:
                query_plan.warnings.append(
                    f"Nested loop with high row count ({actual_rows} rows)"
                )
                query_plan.suggestions.append(
                    "Consider using hash join or merge join instead of nested loop"
                )
        
        # Check for index usage
        elif 'Index' in node_type:
            index_name = node.get('Index Name', 'unknown')
            query_plan.index_usage.append(f"{node_type}: {index_name}")
        
        # Check for sorts that could benefit from indexes
        elif node_type == 'Sort':
            sort_key = node.get('Sort Key', [])
            if sort_key:
                query_plan.suggestions.append(
                    f"Consider adding an index on columns: {', '.join(sort_key)}"
                )
        
        # Check for hash joins with memory spilling
        elif node_type == 'Hash Join':
            if 'Buckets' in node and 'Batches' in node:
                batches = node.get('Batches', 1)
                if batches > 1:
                    query_plan.warnings.append(
                        f"Hash join spilled to disk ({batches} batches)"
                    )
                    query_plan.suggestions.append(
                        "Consider increasing work_mem or optimizing the join condition"
                    )
        
        # Recursively analyze child nodes
        for child_key in ['Plans', 'Inner', 'Outer']:
            if child_key in node:
                child_nodes = node[child_key]
                if isinstance(child_nodes, list):
                    for child_node in child_nodes:
                        self._analyze_plan_node(query_plan, child_node)
                else:
                    self._analyze_plan_node(query_plan, child_nodes)
    
    def analyze_slow_queries(self, slow_queries: List[Dict]) -> List[Dict[str, Any]]:
        """Analyze multiple slow queries and provide optimization recommendations"""
        analyzed_queries = []
        
        for slow_query in slow_queries:
            query_text = slow_query.get('query_text', '')
            if not query_text:
                continue
            
            try:
                # Analyze the query plan
                query_plan = self.analyze_query(query_text)
                
                analyzed_query = {
                    'original_query': slow_query,
                    'execution_time_ms': query_plan.execution_time,
                    'planning_time_ms': query_plan.planning_time,
                    'total_cost': query_plan.total_cost,
                    'node_type': query_plan.node_type,
                    'index_usage': query_plan.index_usage,
                    'warnings': query_plan.warnings,
                    'suggestions': query_plan.suggestions,
                    'optimization_priority': self._calculate_optimization_priority(query_plan)
                }
                
                analyzed_queries.append(analyzed_query)
                
            except Exception as e:
                logger.error(f"❌ Failed to analyze slow query: {str(e)}")
                analyzed_queries.append({
                    'original_query': slow_query,
                    'error': str(e),
                    'optimization_priority': 'unknown'
                })
        
        # Sort by optimization priority
        priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3, 'unknown': 4}
        analyzed_queries.sort(key=lambda x: priority_order.get(x.get('optimization_priority', 'unknown'), 4))
        
        return analyzed_queries
    
    def _calculate_optimization_priority(self, query_plan: QueryPlan) -> str:
        """Calculate optimization priority based on query plan analysis"""
        score = 0
        
        # High execution time
        if query_plan.execution_time > 1000:  # > 1 second
            score += 3
        elif query_plan.execution_time > 500:  # > 500ms
            score += 2
        elif query_plan.execution_time > 100:  # > 100ms
            score += 1
        
        # High cost
        if query_plan.total_cost > 10000:
            score += 2
        elif query_plan.total_cost > 1000:
            score += 1
        
        # Number of warnings
        score += len(query_plan.warnings)
        
        # Specific performance issues
        for warning in query_plan.warnings:
            if 'Sequential scan' in warning:
                score += 2
            elif 'spilled to disk' in warning:
                score += 2
            elif 'Nested loop' in warning:
                score += 1
        
        # Determine priority
        if score >= 6:
            return 'critical'
        elif score >= 4:
            return 'high'
        elif score >= 2:
            return 'medium'
        elif score >= 1:
            return 'low'
        else:
            return 'low'
    
    def get_index_recommendations(self, table_name: str = 'user_profiles') -> List[Dict[str, Any]]:
        """Get index recommendations for a specific table"""
        recommendations = []
        
        try:
            with self.session_factory() as session:
                # Get table statistics
                stats_query = text("""
                    SELECT 
                        schemaname,
                        tablename,
                        attname,
                        n_distinct,
                        correlation,
                        most_common_vals,
                        most_common_freqs
                    FROM pg_stats 
                    WHERE tablename = :table_name
                    ORDER BY n_distinct DESC
                """)
                
                result = session.execute(stats_query, {'table_name': table_name})
                stats = result.fetchall()
                
                # Analyze column statistics for index recommendations
                for stat in stats:
                    column_name = stat.attname
                    n_distinct = stat.n_distinct or 0
                    correlation = stat.correlation or 0
                    
                    recommendation = {
                        'table': table_name,
                        'column': column_name,
                        'distinct_values': n_distinct,
                        'correlation': correlation,
                        'recommendation': '',
                        'priority': 'low'
                    }
                    
                    # High cardinality columns are good for indexes
                    if n_distinct > 100:
                        recommendation['recommendation'] = f"Good candidate for B-tree index (high cardinality: {n_distinct})"
                        recommendation['priority'] = 'medium'
                    
                    # Low correlation suggests random distribution (good for indexes)
                    if abs(correlation) < 0.1:
                        recommendation['recommendation'] += f" Low correlation ({correlation:.3f}) suggests good index performance"
                        recommendation['priority'] = 'high' if n_distinct > 100 else 'medium'
                    
                    if recommendation['recommendation']:
                        recommendations.append(recommendation)
                
                # Get missing index suggestions from pg_stat_user_tables
                missing_indexes_query = text("""
                    SELECT 
                        schemaname,
                        tablename,
                        seq_scan,
                        seq_tup_read,
                        idx_scan,
                        idx_tup_fetch,
                        CASE 
                            WHEN seq_scan > 0 THEN seq_tup_read / seq_scan 
                            ELSE 0 
                        END as avg_seq_read
                    FROM pg_stat_user_tables 
                    WHERE tablename = :table_name
                """)
                
                result = session.execute(missing_indexes_query, {'table_name': table_name})
                table_stats = result.fetchone()
                
                if table_stats and table_stats.seq_scan > table_stats.idx_scan:
                    recommendations.append({
                        'table': table_name,
                        'column': 'multiple',
                        'recommendation': f"Table has more sequential scans ({table_stats.seq_scan}) than index scans ({table_stats.idx_scan})",
                        'priority': 'high',
                        'avg_seq_read': table_stats.avg_seq_read
                    })
                
        except Exception as e:
            logger.error(f"❌ Failed to get index recommendations: {str(e)}")
            recommendations.append({
                'table': table_name,
                'error': str(e),
                'recommendation': 'Failed to analyze table statistics'
            })
        
        return recommendations
    
    def explain_query_simple(self, query: str, parameters: Optional[Dict] = None) -> Dict[str, Any]:
        """Get a simple EXPLAIN (without ANALYZE) for query planning"""
        try:
            with self.session_factory() as session:
                explain_query = f"EXPLAIN (FORMAT JSON) {query}"
                
                if parameters:
                    result = session.execute(text(explain_query), parameters)
                else:
                    result = session.execute(text(explain_query))
                
                plan_data = result.fetchone()[0]
                
                if isinstance(plan_data, list) and len(plan_data) > 0:
                    plan_info = plan_data[0]
                else:
                    plan_info = plan_data
                
                return {
                    'query': query[:200],
                    'plan': plan_info,
                    'estimated_cost': plan_info.get('Plan', {}).get('Total Cost', 0),
                    'estimated_rows': plan_info.get('Plan', {}).get('Plan Rows', 0),
                    'node_type': plan_info.get('Plan', {}).get('Node Type', 'Unknown')
                }
                
        except Exception as e:
            logger.error(f"❌ Simple query explain failed: {str(e)}")
            return {
                'query': query[:200],
                'error': str(e),
                'estimated_cost': 0,
                'estimated_rows': 0
            }

def get_query_analyzer(session_factory) -> QueryPlanAnalyzer:
    """Get a query plan analyzer instance"""
    return QueryPlanAnalyzer(session_factory)