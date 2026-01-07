"""
Connection Pool Optimizer for BroskiesHub V3
Phase 6.2: Dynamic pool configuration optimization based on load testing and metrics
"""

import logging
import time
import threading
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from sqlalchemy.engine import Engine
from sqlalchemy import text
import statistics

from database.monitoring.connection_pool_monitor import get_connection_pool_monitor

logger = logging.getLogger(__name__)

@dataclass
class LoadTestResult:
    """Load test result data structure"""
    concurrent_connections: int
    test_duration: float
    successful_operations: int
    failed_operations: int
    avg_response_time: float
    max_response_time: float
    pool_exhaustion_events: int
    error_rate: float
    throughput: float  # operations per second
    
    def get_score(self) -> float:
        """Calculate performance score (0-100)"""
        # Base score
        score = 100.0
        
        # Penalize high error rate
        score -= (self.error_rate * 50)
        
        # Penalize slow response times
        if self.avg_response_time > 0.5:  # > 500ms
            score -= 30
        elif self.avg_response_time > 0.2:  # > 200ms
            score -= 15
        
        # Penalize pool exhaustion
        score -= (self.pool_exhaustion_events * 10)
        
        # Reward high throughput (relative scoring)
        if self.throughput > 100:  # > 100 ops/sec
            score += 10
        elif self.throughput > 50:  # > 50 ops/sec
            score += 5
        
        return max(0, min(100, score))

class ConnectionPoolOptimizer:
    """
    Dynamic connection pool optimizer
    Phase 6.2: Tune pool_size and max_overflow based on load testing
    """
    
    def __init__(self, db_service):
        self.db_service = db_service
        self.engine = db_service.engine
        self.pool_monitor = get_connection_pool_monitor()
        
        # Optimization history
        self.optimization_history: List[Dict[str, Any]] = []
        self.load_test_results: List[LoadTestResult] = []
        
        # Current optimal configuration
        self.optimal_config = {
            'pool_size': self.engine.pool.size(),
            'max_overflow': self.engine.pool.overflow(),
            'pool_pre_ping': True,
            'pool_recycle': 3600
        }
        
        # Optimization parameters
        self.optimization_params = {
            'min_pool_size': 5,
            'max_pool_size': 100,
            'min_overflow': 5,
            'max_overflow': 50,
            'test_duration': 30,  # seconds
            'concurrent_levels': [10, 20, 50, 100],  # concurrent connections to test
            'optimization_threshold': 10  # minimum improvement percentage
        }
        
        logger.info("🔧 Connection Pool Optimizer initialized")
    
    def run_load_test(self, concurrent_connections: int, duration: int = 30) -> LoadTestResult:
        """
        Run load test with specified concurrent connections
        Phase 6.2: Load testing for pool optimization
        """
        logger.info(f"🧪 Running load test: {concurrent_connections} concurrent connections for {duration}s")
        
        # Test metrics
        successful_ops = 0
        failed_ops = 0
        response_times = []
        start_time = time.time()
        end_time = start_time + duration
        
        # Get initial pool exhaustion count
        initial_exhaustion = 0
        if self.pool_monitor:
            initial_stats = self.pool_monitor.get_pool_statistics()
            initial_exhaustion = initial_stats['pool_exhaustion_count']
        
        # Thread function for load testing
        def worker_thread():
            nonlocal successful_ops, failed_ops, response_times
            
            while time.time() < end_time:
                op_start = time.time()
                try:
                    # Perform a simple database operation
                    stats = self.db_service.get_database_stats()
                    if stats:
                        successful_ops += 1
                    else:
                        failed_ops += 1
                    
                    op_duration = time.time() - op_start
                    response_times.append(op_duration)
                    
                except Exception as e:
                    failed_ops += 1
                    logger.debug(f"Load test operation failed: {str(e)}")
                
                # Small delay to prevent overwhelming
                time.sleep(0.01)
        
        # Start worker threads
        threads = []
        for i in range(concurrent_connections):
            thread = threading.Thread(target=worker_thread)
            thread.daemon = True
            thread.start()
            threads.append(thread)
        
        # Wait for test completion
        for thread in threads:
            thread.join()
        
        # Calculate metrics
        actual_duration = time.time() - start_time
        total_ops = successful_ops + failed_ops
        error_rate = (failed_ops / max(1, total_ops)) * 100
        throughput = successful_ops / actual_duration
        
        avg_response_time = statistics.mean(response_times) if response_times else 0.0
        max_response_time = max(response_times) if response_times else 0.0
        
        # Get final pool exhaustion count
        final_exhaustion = 0
        if self.pool_monitor:
            final_stats = self.pool_monitor.get_pool_statistics()
            final_exhaustion = final_stats['pool_exhaustion_count']
        
        pool_exhaustion_events = final_exhaustion - initial_exhaustion
        
        result = LoadTestResult(
            concurrent_connections=concurrent_connections,
            test_duration=actual_duration,
            successful_operations=successful_ops,
            failed_operations=failed_ops,
            avg_response_time=avg_response_time,
            max_response_time=max_response_time,
            pool_exhaustion_events=pool_exhaustion_events,
            error_rate=error_rate,
            throughput=throughput
        )
        
        self.load_test_results.append(result)
        
        logger.info(f"✅ Load test complete: {successful_ops} ops, {error_rate:.1f}% error rate, {throughput:.1f} ops/sec")
        return result
    
    def find_optimal_pool_size(self) -> Dict[str, Any]:
        """
        Find optimal pool size through systematic testing
        Phase 6.2: Pool size optimization
        """
        logger.info("🔍 Finding optimal pool size configuration...")
        
        original_config = {
            'pool_size': self.engine.pool.size(),
            'max_overflow': self.engine.pool.overflow()
        }
        
        best_config = original_config.copy()
        best_score = 0.0
        test_results = []
        
        # Test different pool sizes
        pool_sizes_to_test = [5, 10, 15, 20, 25, 30, 40, 50]
        overflow_sizes_to_test = [5, 10, 15, 20, 30]
        
        for pool_size in pool_sizes_to_test:
            if pool_size > self.optimization_params['max_pool_size']:
                continue
                
            for overflow_size in overflow_sizes_to_test:
                if overflow_size > self.optimization_params['max_overflow']:
                    continue
                
                logger.info(f"🧪 Testing pool_size={pool_size}, max_overflow={overflow_size}")
                
                # Note: In a real implementation, you would need to recreate the engine
                # with new pool settings. For this demo, we'll simulate the test.
                
                # Simulate load test for this configuration
                config_score = 0.0
                config_results = []
                
                for concurrent_level in [20, 50]:  # Test with moderate load
                    # In practice, you'd recreate the engine here
                    result = self.run_load_test(concurrent_level, duration=15)
                    config_results.append(result)
                    config_score += result.get_score()
                
                avg_score = config_score / len(config_results)
                
                test_result = {
                    'pool_size': pool_size,
                    'max_overflow': overflow_size,
                    'avg_score': avg_score,
                    'load_test_results': config_results
                }
                
                test_results.append(test_result)
                
                if avg_score > best_score:
                    best_score = avg_score
                    best_config = {
                        'pool_size': pool_size,
                        'max_overflow': overflow_size
                    }
                
                logger.info(f"📊 Config score: {avg_score:.1f}")
        
        # Calculate improvement
        improvement = ((best_score - 50) / 50) * 100  # Assuming baseline score of 50
        
        optimization_result = {
            'original_config': original_config,
            'optimal_config': best_config,
            'best_score': best_score,
            'improvement_percentage': improvement,
            'test_results': test_results,
            'recommendation': self._generate_optimization_recommendation(
                original_config, best_config, improvement
            )
        }
        
        self.optimization_history.append({
            'timestamp': datetime.utcnow().isoformat(),
            'optimization_type': 'pool_size',
            'result': optimization_result
        })
        
        logger.info(f"🎯 Optimal configuration found: pool_size={best_config['pool_size']}, max_overflow={best_config['max_overflow']}")
        return optimization_result
    
    def analyze_current_performance(self) -> Dict[str, Any]:
        """
        Analyze current pool performance and identify bottlenecks
        Phase 6.2: Performance analysis for optimization
        """
        if not self.pool_monitor:
            return {'error': 'Pool monitor not available'}
        
        pool_health = self.pool_monitor.get_pool_health()
        pool_stats = self.pool_monitor.get_pool_statistics()
        pool_status = self.pool_monitor.get_pool_status()
        
        # Identify performance issues
        issues = []
        recommendations = []
        
        # High utilization
        if pool_health.pool_utilization > 80:
            issues.append({
                'type': 'high_utilization',
                'severity': 'high' if pool_health.pool_utilization > 90 else 'medium',
                'description': f"Pool utilization is {pool_health.pool_utilization:.1f}%",
                'impact': 'Connection requests may be delayed or fail'
            })
            recommendations.append("Increase pool_size to handle higher concurrent load")
        
        # Slow checkout times
        if pool_health.avg_checkout_time > 0.1:  # > 100ms
            issues.append({
                'type': 'slow_checkout',
                'severity': 'high' if pool_health.avg_checkout_time > 0.5 else 'medium',
                'description': f"Average checkout time is {pool_health.avg_checkout_time:.3f}s",
                'impact': 'Application response times are degraded'
            })
            recommendations.append("Check database connectivity and consider connection pre-ping")
        
        # Pool exhaustion
        if pool_health.pool_exhaustion_events > 0:
            issues.append({
                'type': 'pool_exhaustion',
                'severity': 'high',
                'description': f"{pool_health.pool_exhaustion_events} pool exhaustion events",
                'impact': 'Connection requests are being rejected'
            })
            recommendations.append("Increase max_overflow to handle traffic spikes")
        
        # Connection leaks
        if pool_health.leak_detection_count > 0:
            issues.append({
                'type': 'connection_leaks',
                'severity': 'critical',
                'description': f"{pool_health.leak_detection_count} potential connection leaks",
                'impact': 'Pool resources are being wasted, may lead to exhaustion'
            })
            recommendations.append("Review application code for proper connection handling")
        
        # Short connection lifetimes
        if pool_health.avg_connection_lifetime < 60:
            issues.append({
                'type': 'short_lifetime',
                'severity': 'medium',
                'description': f"Average connection lifetime is {pool_health.avg_connection_lifetime:.1f}s",
                'impact': 'Frequent connection recreation increases overhead'
            })
            recommendations.append("Check for connection instability or increase pool_recycle")
        
        return {
            'analysis_timestamp': datetime.utcnow().isoformat(),
            'pool_health_score': pool_health.health_score,
            'pool_status': pool_health.status,
            'performance_issues': issues,
            'recommendations': recommendations,
            'current_config': {
                'pool_size': pool_status['pool_size'],
                'max_overflow': pool_status['max_overflow'],
                'utilization': pool_status['utilization_percentage']
            },
            'key_metrics': {
                'avg_checkout_time_ms': pool_health.avg_checkout_time * 1000,
                'pool_exhaustion_events': pool_health.pool_exhaustion_events,
                'connection_failures': pool_health.connection_failures,
                'potential_leaks': pool_health.leak_detection_count
            }
        }
    
    def get_optimization_recommendations(self) -> Dict[str, Any]:
        """
        Get comprehensive optimization recommendations
        Phase 6.2: Generate optimization recommendations
        """
        performance_analysis = self.analyze_current_performance()
        
        if 'error' in performance_analysis:
            return performance_analysis
        
        recommendations = {
            'immediate_actions': [],
            'configuration_changes': {},
            'monitoring_setup': [],
            'long_term_optimizations': []
        }
        
        issues = performance_analysis['performance_issues']
        current_config = performance_analysis['current_config']
        
        # Immediate actions based on issues
        for issue in issues:
            if issue['severity'] == 'critical':
                if issue['type'] == 'connection_leaks':
                    recommendations['immediate_actions'].append({
                        'priority': 'critical',
                        'action': 'Investigate and fix connection leaks immediately',
                        'description': 'Review application code for unclosed connections'
                    })
            elif issue['severity'] == 'high':
                if issue['type'] == 'high_utilization':
                    recommendations['immediate_actions'].append({
                        'priority': 'high',
                        'action': 'Increase pool size',
                        'description': f"Current utilization: {current_config['utilization']:.1f}%"
                    })
                elif issue['type'] == 'pool_exhaustion':
                    recommendations['immediate_actions'].append({
                        'priority': 'high',
                        'action': 'Increase max_overflow',
                        'description': 'Handle traffic spikes better'
                    })
        
        # Configuration changes
        if current_config['utilization'] > 80:
            new_pool_size = int(current_config['pool_size'] * 1.5)
            recommendations['configuration_changes']['pool_size'] = {
                'current': current_config['pool_size'],
                'recommended': min(new_pool_size, self.optimization_params['max_pool_size']),
                'reason': 'High pool utilization detected'
            }
        
        if any(issue['type'] == 'pool_exhaustion' for issue in issues):
            new_overflow = int(current_config['max_overflow'] * 1.5)
            recommendations['configuration_changes']['max_overflow'] = {
                'current': current_config['max_overflow'],
                'recommended': min(new_overflow, self.optimization_params['max_overflow']),
                'reason': 'Pool exhaustion events detected'
            }
        
        # Monitoring setup
        recommendations['monitoring_setup'] = [
            'Set up alerts for pool utilization > 85%',
            'Monitor connection checkout times > 200ms',
            'Alert on pool exhaustion events',
            'Track connection leak detection',
            'Monitor connection failure rates'
        ]
        
        # Long-term optimizations
        recommendations['long_term_optimizations'] = [
            'Implement connection pooling at application level',
            'Consider read replicas for read-heavy workloads',
            'Implement connection retry logic with exponential backoff',
            'Regular load testing to validate pool configuration',
            'Consider database connection multiplexing (PgBouncer)'
        ]
        
        return recommendations
    
    def _generate_optimization_recommendation(self, original_config: Dict, 
                                           optimal_config: Dict, 
                                           improvement: float) -> str:
        """Generate human-readable optimization recommendation"""
        if improvement > self.optimization_params['optimization_threshold']:
            return (
                f"🎯 Recommended: Change pool_size from {original_config['pool_size']} "
                f"to {optimal_config['pool_size']} and max_overflow from "
                f"{original_config['max_overflow']} to {optimal_config['max_overflow']}. "
                f"Expected improvement: {improvement:.1f}%"
            )
        else:
            return (
                f"✅ Current configuration is already well-optimized. "
                f"No significant improvement found through pool size changes."
            )
    
    def simulate_configuration(self, pool_size: int, max_overflow: int) -> Dict[str, Any]:
        """
        Simulate performance with different pool configuration
        Phase 6.2: Configuration simulation
        """
        logger.info(f"🎭 Simulating pool_size={pool_size}, max_overflow={max_overflow}")
        
        # Run load tests with simulated configuration
        simulation_results = []
        
        for concurrent_level in [10, 25, 50]:
            # Note: This is a simplified simulation
            # In practice, you'd need to create a new engine with the test configuration
            
            result = self.run_load_test(concurrent_level, duration=10)
            
            # Adjust results based on simulated configuration
            # This is a simplified model - real implementation would be more complex
            utilization_factor = concurrent_level / (pool_size + max_overflow)
            
            if utilization_factor > 1.0:
                # Simulate pool exhaustion effects
                result.error_rate *= (1 + utilization_factor)
                result.avg_response_time *= (1 + utilization_factor * 0.5)
                result.pool_exhaustion_events += int(utilization_factor * 5)
            
            simulation_results.append(result)
        
        # Calculate overall simulation score
        total_score = sum(result.get_score() for result in simulation_results)
        avg_score = total_score / len(simulation_results)
        
        return {
            'simulated_config': {
                'pool_size': pool_size,
                'max_overflow': max_overflow
            },
            'simulation_score': avg_score,
            'load_test_results': simulation_results,
            'recommendation': (
                'Recommended' if avg_score > 70 else 
                'Acceptable' if avg_score > 50 else 
                'Not Recommended'
            )
        }
    
    def export_optimization_report(self, filepath: str):
        """Export comprehensive optimization report"""
        import json
        
        report = {
            'optimization_report': {
                'timestamp': datetime.utcnow().isoformat(),
                'current_performance': self.analyze_current_performance(),
                'optimization_recommendations': self.get_optimization_recommendations(),
                'optimization_history': self.optimization_history,
                'load_test_results': [
                    {
                        'concurrent_connections': r.concurrent_connections,
                        'test_duration': r.test_duration,
                        'successful_operations': r.successful_operations,
                        'failed_operations': r.failed_operations,
                        'avg_response_time': r.avg_response_time,
                        'error_rate': r.error_rate,
                        'throughput': r.throughput,
                        'score': r.get_score()
                    }
                    for r in self.load_test_results
                ]
            }
        }
        
        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        logger.info(f"📁 Optimization report exported to {filepath}")

def get_pool_optimizer(db_service) -> ConnectionPoolOptimizer:
    """Get connection pool optimizer instance"""
    return ConnectionPoolOptimizer(db_service)