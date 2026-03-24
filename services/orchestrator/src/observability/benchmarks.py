"""
Performance Benchmarks - Track latency, accuracy, and cost metrics

This module provides comprehensive benchmarking for the Text2SQL pipeline:
- Per-query metrics (latency breakdown, tokens, confidence)
- Aggregate statistics (P50, P95, P99 latencies)
- Cost tracking
- Accuracy monitoring
- Alerting on threshold violations
"""

import time
import json
import statistics
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import threading


class BenchmarkTracker:
    """
    Track and analyze performance metrics for Text2SQL queries.
    
    Thread-safe implementation that tracks:
    - Latency (total and breakdown by phase)
    - Token usage
    - Confidence scores
    - Success/failure rates
    - Schema pruning effectiveness
    """
    
    def __init__(self, max_history: int = 10000):
        self.max_history = max_history
        self._queries: List[Dict[str, Any]] = []
        self._lock = threading.Lock()
        
        # Running statistics
        self._total_queries = 0
        self._successful_queries = 0
        self._failed_queries = 0
        self._total_tokens = 0
        self._total_latency_ms = 0.0
        
        # Latency breakdown
        self._preprocessing_latencies: List[float] = []
        self._context_latencies: List[float] = []
        self._llm_latencies: List[float] = []
        self._validation_latencies: List[float] = []
        
        # Schema pruning stats
        self._tables_pruned_from: List[int] = []
        self._tables_pruned_to: List[int] = []
        
        # Confidence scores
        self._confidence_scores: List[float] = []
    
    def record_query(self, query_data: Dict[str, Any]):
        """
        Record metrics for a single query.
        
        Args:
            query_data: Dictionary containing query metrics:
                - query: str (the natural language query)
                - total_latency_ms: float
                - preprocessing_latency_ms: float (optional)
                - context_latency_ms: float (optional)
                - llm_latency_ms: float (optional)
                - validation_latency_ms: float (optional)
                - tokens_used: int (optional)
                - confidence_score: float (optional)
                - success: bool
                - tables_pruned_from: int (optional)
                - tables_pruned_to: int (optional)
                - error: str (optional, if failed)
        """
        with self._lock:
            # Add timestamp
            query_data["timestamp"] = datetime.now().isoformat()
            
            # Add to history (with limit)
            if len(self._queries) >= self.max_history:
                # Remove oldest 10% when at capacity
                remove_count = self.max_history // 10
                self._queries = self._queries[remove_count:]
                
                # Also trim latency lists
                trim_count = len(self._preprocessing_latencies) // 10
                if trim_count > 0:
                    self._preprocessing_latencies = self._preprocessing_latencies[trim_count:]
                    self._context_latencies = self._context_latencies[trim_count:]
                    self._llm_latencies = self._llm_latencies[trim_count:]
                    self._validation_latencies = self._validation_latencies[trim_count:]
                    self._tables_pruned_from = self._tables_pruned_from[trim_count:]
                    self._tables_pruned_to = self._tables_pruned_to[trim_count:]
                    self._confidence_scores = self._confidence_scores[trim_count:]
            
            self._queries.append(query_data)
            
            # Update running statistics
            self._total_queries += 1
            
            if query_data.get("success", False):
                self._successful_queries += 1
            else:
                self._failed_queries += 1
            
            # Track latencies
            total_latency = query_data.get("total_latency_ms", 0)
            self._total_latency_ms += total_latency
            
            if "preprocessing_latency_ms" in query_data:
                self._preprocessing_latencies.append(query_data["preprocessing_latency_ms"])
            
            if "context_latency_ms" in query_data:
                self._context_latencies.append(query_data["context_latency_ms"])
            
            if "llm_latency_ms" in query_data:
                self._llm_latencies.append(query_data["llm_latency_ms"])
            
            if "validation_latency_ms" in query_data:
                self._validation_latencies.append(query_data["validation_latency_ms"])
            
            # Track tokens
            tokens = query_data.get("tokens_used", 0)
            self._total_tokens += tokens
            
            # Track schema pruning
            if "tables_pruned_from" in query_data:
                self._tables_pruned_from.append(query_data["tables_pruned_from"])
            if "tables_pruned_to" in query_data:
                self._tables_pruned_to.append(query_data["tables_pruned_to"])
            
            # Track confidence
            if "confidence_score" in query_data:
                self._confidence_scores.append(query_data["confidence_score"])
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get a summary of all benchmark metrics.
        
        Returns:
            Dictionary with aggregate statistics
        """
        with self._lock:
            if self._total_queries == 0:
                return self._empty_summary()
            
            # Calculate percentiles
            all_latencies = [q.get("total_latency_ms", 0) for q in self._queries]
            
            summary = {
                # Basic counts
                "total_queries": self._total_queries,
                "successful_queries": self._successful_queries,
                "failed_queries": self._failed_queries,
                "success_rate": self._successful_queries / max(self._total_queries, 1),
                
                # Latency statistics
                "avg_latency_ms": self._total_latency_ms / max(self._total_queries, 1),
                "p50_latency_ms": self._calculate_percentile(all_latencies, 50),
                "p95_latency_ms": self._calculate_percentile(all_latencies, 95),
                "p99_latency_ms": self._calculate_percentile(all_latencies, 99),
                "min_latency_ms": min(all_latencies) if all_latencies else 0,
                "max_latency_ms": max(all_latencies) if all_latencies else 0,
                
                # Latency breakdown
                "avg_preprocessing_ms": statistics.mean(self._preprocessing_latencies) if self._preprocessing_latencies else 0,
                "avg_context_ms": statistics.mean(self._context_latencies) if self._context_latencies else 0,
                "avg_llm_ms": statistics.mean(self._llm_latencies) if self._llm_latencies else 0,
                "avg_validation_ms": statistics.mean(self._validation_latencies) if self._validation_latencies else 0,
                
                # Token statistics
                "total_tokens": self._total_tokens,
                "avg_tokens_per_query": self._total_tokens / max(self._total_queries, 1),
                
                # Schema pruning statistics
                "avg_tables_pruned_from": statistics.mean(self._tables_pruned_from) if self._tables_pruned_from else 0,
                "avg_tables_pruned_to": statistics.mean(self._tables_pruned_to) if self._tables_pruned_to else 0,
                "avg_tables_pruned_percent": (
                    (statistics.mean(self._tables_pruned_from) - statistics.mean(self._tables_pruned_to)) 
                    / max(statistics.mean(self._tables_pruned_from), 1) * 100
                    if self._tables_pruned_from else 0
                ),
                
                # Confidence statistics
                "avg_confidence_score": statistics.mean(self._confidence_scores) if self._confidence_scores else 0,
                "min_confidence_score": min(self._confidence_scores) if self._confidence_scores else 0,
                "max_confidence_score": max(self._confidence_scores) if self._confidence_scores else 0,
                
                # Cost estimate (assuming $0.00025 per 1K tokens for Gemini)
                "estimated_cost_usd": self._total_tokens * 0.00000025,
                "estimated_cost_per_1000_queries_usd": (
                    (self._total_tokens * 0.00000025) / max(self._total_queries, 1) * 1000
                ),
                
                # Time range
                "first_query_time": self._queries[0]["timestamp"] if self._queries else None,
                "last_query_time": self._queries[-1]["timestamp"] if self._queries else None,
            }
            
            return summary
    
    def get_recent_queries(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get the most recent queries"""
        with self._lock:
            return self._queries[-limit:]
    
    def get_slow_queries(self, threshold_ms: float = 3000) -> List[Dict[str, Any]]:
        """Get queries slower than the threshold"""
        with self._lock:
            return [q for q in self._queries if q.get("total_latency_ms", 0) > threshold_ms]
    
    def get_failed_queries(self) -> List[Dict[str, Any]]:
        """Get all failed queries"""
        with self._lock:
            return [q for q in self._queries if not q.get("success", False)]
    
    def get_latency_breakdown(self) -> Dict[str, float]:
        """Get average latency breakdown by phase"""
        with self._lock:
            return {
                "preprocessing_ms": statistics.mean(self._preprocessing_latencies) if self._preprocessing_latencies else 0,
                "context_ms": statistics.mean(self._context_latencies) if self._context_latencies else 0,
                "llm_ms": statistics.mean(self._llm_latencies) if self._llm_latencies else 0,
                "validation_ms": statistics.mean(self._validation_latencies) if self._validation_latencies else 0,
            }
    
    def get_percentile_report(self) -> Dict[str, float]:
        """Get detailed percentile report for latencies"""
        with self._lock:
            all_latencies = [q.get("total_latency_ms", 0) for q in self._queries]
            
            if not all_latencies:
                return {}
            
            return {
                "p50": self._calculate_percentile(all_latencies, 50),
                "p75": self._calculate_percentile(all_latencies, 75),
                "p90": self._calculate_percentile(all_latencies, 90),
                "p95": self._calculate_percentile(all_latencies, 95),
                "p99": self._calculate_percentile(all_latencies, 99),
                "p99.9": self._calculate_percentile(all_latencies, 99.9),
            }
    
    def check_performance_targets(self, targets: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check if current performance meets targets.
        
        Args:
            targets: Dictionary of target values:
                - p50_latency_ms
                - p95_latency_ms
                - accuracy_target
                - llm_calls_per_query
                - avg_tokens_per_query
                - cost_per_1000_queries_usd
        
        Returns:
            Dictionary with pass/fail status for each target
        """
        summary = self.get_summary()
        
        results = {
            "all_targets_met": True,
            "checks": {},
        }
        
        # Check P50 latency
        if "p50_latency_ms" in targets:
            passed = summary["p50_latency_ms"] <= targets["p50_latency_ms"]
            results["checks"]["p50_latency"] = {
                "target": targets["p50_latency_ms"],
                "actual": summary["p50_latency_ms"],
                "passed": passed,
            }
            if not passed:
                results["all_targets_met"] = False
        
        # Check P95 latency
        if "p95_latency_ms" in targets:
            passed = summary["p95_latency_ms"] <= targets["p95_latency_ms"]
            results["checks"]["p95_latency"] = {
                "target": targets["p95_latency_ms"],
                "actual": summary["p95_latency_ms"],
                "passed": passed,
            }
            if not passed:
                results["all_targets_met"] = False
        
        # Check success rate (accuracy proxy)
        if "accuracy_target" in targets:
            passed = summary["success_rate"] >= targets["accuracy_target"]
            results["checks"]["success_rate"] = {
                "target": targets["accuracy_target"],
                "actual": summary["success_rate"],
                "passed": passed,
            }
            if not passed:
                results["all_targets_met"] = False
        
        # Check tokens per query
        if "avg_tokens_per_query" in targets:
            passed = summary["avg_tokens_per_query"] <= targets["avg_tokens_per_query"]
            results["checks"]["avg_tokens_per_query"] = {
                "target": targets["avg_tokens_per_query"],
                "actual": summary["avg_tokens_per_query"],
                "passed": passed,
            }
            if not passed:
                results["all_targets_met"] = False
        
        # Check cost per 1000 queries
        if "cost_per_1000_queries_usd" in targets:
            passed = summary["estimated_cost_per_1000_queries_usd"] <= targets["cost_per_1000_queries_usd"]
            results["checks"]["cost_per_1000_queries"] = {
                "target": targets["cost_per_1000_queries_usd"],
                "actual": summary["estimated_cost_per_1000_queries_usd"],
                "passed": passed,
            }
            if not passed:
                results["all_targets_met"] = False
        
        return results
    
    def export_to_json(self, filepath: str):
        """Export all query data to JSON file"""
        with self._lock:
            with open(filepath, 'w') as f:
                json.dump({
                    "summary": self.get_summary(),
                    "queries": self._queries,
                    "exported_at": datetime.now().isoformat(),
                }, f, indent=2)
    
    def print_summary(self):
        """Print a formatted summary to console"""
        summary = self.get_summary()
        
        print("\n" + "=" * 70)
        print("TEXT2SQL PERFORMANCE BENCHMARKS")
        print("=" * 70)
        print(f"Total Queries:           {summary['total_queries']}")
        print(f"Success Rate:            {summary['success_rate']*100:.1f}%")
        print("-" * 70)
        print("Latency:")
        print(f"  Average:               {summary['avg_latency_ms']:.2f}ms")
        print(f"  P50:                   {summary['p50_latency_ms']:.2f}ms")
        print(f"  P95:                   {summary['p95_latency_ms']:.2f}ms")
        print(f"  P99:                   {summary['p99_latency_ms']:.2f}ms")
        print("-" * 70)
        print("Latency Breakdown:")
        print(f"  Preprocessing:         {summary['avg_preprocessing_ms']:.2f}ms")
        print(f"  Context Enrichment:    {summary['avg_context_ms']:.2f}ms")
        print(f"  LLM Generation:        {summary['avg_llm_ms']:.2f}ms")
        print(f"  Validation:            {summary['avg_validation_ms']:.2f}ms")
        print("-" * 70)
        print("Schema Pruning:")
        print(f"  Avg Tables (Before):   {summary['avg_tables_pruned_from']:.1f}")
        print(f"  Avg Tables (After):    {summary['avg_tables_pruned_to']:.1f}")
        print(f"  Reduction:             {summary['avg_tables_pruned_percent']:.1f}%")
        print("-" * 70)
        print("Token Usage:")
        print(f"  Total Tokens:          {summary['total_tokens']:,}")
        print(f"  Avg per Query:         {summary['avg_tokens_per_query']:.1f}")
        print("-" * 70)
        print("Confidence:")
        print(f"  Average Score:         {summary['avg_confidence_score']:.2f}")
        print(f"  Min Score:             {summary['min_confidence_score']:.2f}")
        print(f"  Max Score:             {summary['max_confidence_score']:.2f}")
        print("-" * 70)
        print("Cost Estimate:")
        print(f"  Total:                 ${summary['estimated_cost_usd']:.4f}")
        print(f"  Per 1000 Queries:      ${summary['estimated_cost_per_1000_queries_usd']:.2f}")
        print("=" * 70)
    
    def _empty_summary(self) -> Dict[str, Any]:
        """Return empty summary when no queries recorded"""
        return {
            "total_queries": 0,
            "successful_queries": 0,
            "failed_queries": 0,
            "success_rate": 0.0,
            "avg_latency_ms": 0.0,
            "p50_latency_ms": 0.0,
            "p95_latency_ms": 0.0,
            "p99_latency_ms": 0.0,
            "min_latency_ms": 0.0,
            "max_latency_ms": 0.0,
            "avg_preprocessing_ms": 0.0,
            "avg_context_ms": 0.0,
            "avg_llm_ms": 0.0,
            "avg_validation_ms": 0.0,
            "total_tokens": 0,
            "avg_tokens_per_query": 0.0,
            "avg_tables_pruned_from": 0.0,
            "avg_tables_pruned_to": 0.0,
            "avg_tables_pruned_percent": 0.0,
            "avg_confidence_score": 0.0,
            "min_confidence_score": 0.0,
            "max_confidence_score": 0.0,
            "estimated_cost_usd": 0.0,
            "estimated_cost_per_1000_queries_usd": 0.0,
        }
    
    def _calculate_percentile(self, data: List[float], percentile: float) -> float:
        """Calculate percentile of a list of values"""
        if not data:
            return 0.0
        
        sorted_data = sorted(data)
        index = (percentile / 100) * (len(sorted_data) - 1)
        
        if index.is_integer():
            return sorted_data[int(index)]
        
        lower_index = int(index)
        upper_index = lower_index + 1
        
        if upper_index >= len(sorted_data):
            return sorted_data[-1]
        
        fraction = index - lower_index
        return sorted_data[lower_index] + fraction * (sorted_data[upper_index] - sorted_data[lower_index])
    
    def clear(self):
        """Clear all recorded data"""
        with self._lock:
            self._queries.clear()
            self._total_queries = 0
            self._successful_queries = 0
            self._failed_queries = 0
            self._total_tokens = 0
            self._total_latency_ms = 0.0
            self._preprocessing_latencies.clear()
            self._context_latencies.clear()
            self._llm_latencies.clear()
            self._validation_latencies.clear()
            self._tables_pruned_from.clear()
            self._tables_pruned_to.clear()
            self._confidence_scores.clear()


# Global benchmark tracker instance
_global_tracker: Optional[BenchmarkTracker] = None


def get_global_tracker() -> BenchmarkTracker:
    """Get or create the global benchmark tracker"""
    global _global_tracker
    if _global_tracker is None:
        _global_tracker = BenchmarkTracker()
    return _global_tracker


def record_query(query_data: Dict[str, Any]):
    """Record a query using the global tracker"""
    get_global_tracker().record_query(query_data)


def get_benchmark_summary() -> Dict[str, Any]:
    """Get summary from global tracker"""
    return get_global_tracker().get_summary()


def print_benchmarks():
    """Print benchmarks from global tracker"""
    get_global_tracker().print_summary()
