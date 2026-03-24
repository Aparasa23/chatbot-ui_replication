#!/usr/bin/env python3
"""
Run Performance Benchmarks for Text2SQL Pipeline

This script runs a suite of benchmark queries to measure:
- Latency (P50, P95, P99)
- Token usage
- Schema pruning effectiveness
- Confidence scores
- Cost estimates

Usage:
    python scripts/dev/run_benchmarks.py
"""

import sys
import os
import time

# Add orchestrator src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'services', 'orchestrator', 'src'))

from pipelines.text2sql_pipeline import Text2SQLPipeline
from context.schema_context import SchemaContextBuilder
from prompts.prompt_builder import PromptBuilder
from config.pipeline_config import print_config_summary, PERFORMANCE_TARGETS


def run_benchmarks():
    """Run benchmark suite"""
    print("\n" + "=" * 70)
    print("TEXT2SQL PERFORMANCE BENCHMARKS")
    print("=" * 70)
    
    # Print configuration
    print_config_summary()
    
    # Initialize components
    print("\nInitializing pipeline...")
    schema_context = SchemaContextBuilder(use_mock=True)
    prompt_builder = PromptBuilder()
    pipeline = Text2SQLPipeline(schema_context, prompt_builder)
    
    # Benchmark queries
    test_queries = [
        "Show me total expenses by department for last month",
        "What are the top 10 employees by expense amount?",
        "List all pending expenses from last week",
        "Compare expenses between Q3 and Q4",
        "Show me the trend of expenses over the last 6 months",
        "How many expenses were approved by manager John?",
        "What is the average expense amount per vendor?",
        "Find expenses without receipts",
        "Show budget vs actual spending by department",
        "Which department has the highest travel expenses?",
    ]
    
    print(f"\nRunning {len(test_queries)} benchmark queries...\n")
    
    # Run queries
    start_time = time.time()
    for i, query in enumerate(test_queries, 1):
        print(f"[{i}/{len(test_queries)}] Query: {query}")
        try:
            result = pipeline.process_query(query)
            latency = result.get("metrics", {}).get("total_latency_ms", 0)
            confidence = result.get("confidence_score", 0)
            tables = result.get("metrics", {}).get("tables_pruned", 0)
            print(f"      ✓ Latency: {latency:.2f}ms | Confidence: {confidence:.2f} | Tables: {tables}")
        except Exception as e:
            print(f"      ✗ Error: {e}")
    
    total_time = time.time() - start_time
    
    # Get benchmark summary
    print("\n" + "=" * 70)
    pipeline.get_benchmark_summary()
    pipeline.benchmark_tracker.print_summary()
    
    # Check against targets
    print("\n" + "=" * 70)
    print("PERFORMANCE TARGETS CHECK")
    print("=" * 70)
    
    results = pipeline.benchmark_tracker.check_performance_targets(PERFORMANCE_TARGETS)
    
    for check_name, check_data in results["checks"].items():
        status = "✓ PASS" if check_data["passed"] else "✗ FAIL"
        print(f"{check_name:25} Target: {check_data['target']:8} | Actual: {check_data['actual']:8} | {status}")
    
    print("-" * 70)
    overall_status = "✓ ALL TARGETS MET" if results["all_targets_met"] else "✗ SOME TARGETS MISSED"
    print(f"Overall: {overall_status}")
    print("=" * 70)
    
    # Export results
    output_file = "benchmark_results.json"
    pipeline.benchmark_tracker.export_to_json(output_file)
    print(f"\nResults exported to: {output_file}")
    
    # Print sample SQL outputs
    print("\n" + "=" * 70)
    print("SAMPLE SQL OUTPUTS")
    print("=" * 70)
    
    recent_queries = pipeline.benchmark_tracker.get_recent_queries(limit=3)
    for i, query_data in enumerate(recent_queries, 1):
        if query_data.get("success"):
            print(f"\n{i}. Query: {query_data.get('query', 'N/A')}")
            print(f"   SQL: {query_data.get('sql', 'N/A')[:200]}...")
    
    print("\n" + "=" * 70)
    print(f"Total benchmark time: {total_time:.2f}s")
    print("=" * 70 + "\n")
    
    return results["all_targets_met"]


if __name__ == "__main__":
    success = run_benchmarks()
    sys.exit(0 if success else 1)
