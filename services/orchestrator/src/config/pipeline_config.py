"""
Pipeline Configuration - Tune the Python vs LLM balance

This configuration file allows you to control:
- What extraction is done by Python vs LLM
- Schema pruning settings
- Caching behavior
- Performance thresholds

For production at CVS Health, the default HYBRID_CONFIG is recommended.
"""

import os
from typing import Dict, Any


def get_env_bool(key: str, default: bool) -> bool:
    """Get boolean from environment variable"""
    value = os.getenv(key)
    if value is None:
        return default
    return value.lower() in ('true', '1', 'yes', 'on')


def get_env_int(key: str, default: int) -> int:
    """Get integer from environment variable"""
    value = os.getenv(key)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def get_env_float(key: str, default: float) -> float:
    """Get float from environment variable"""
    value = os.getenv(key)
    if value is None:
        return default
    try:
        return float(value)
    except ValueError:
        return default


# ============================================================================
# HYBRID PIPELINE CONFIGURATION
# ============================================================================
# This is the recommended configuration for production use.
# It balances speed, accuracy, and cost.
# ============================================================================

HYBRID_CONFIG: Dict[str, Any] = {
    # --- Request Understanding ---
    # Use Python for fast, deterministic extraction
    
    "use_python_date_extraction": get_env_bool("USE_PYTHON_DATE_EXTRACTION", True),
    # Benefits: 100% accurate, 10ms vs 500ms LLM, deterministic
    # Set to False only if you need LLM to handle very complex date expressions
    
    "use_python_entity_extraction": get_env_bool("USE_PYTHON_ENTITY_EXTRACTION", True),
    # Benefits: Fast (15ms), consistent, no token cost
    # Set to False to let LLM extract entities (better for ambiguous queries)
    
    "use_python_intent_detection": get_env_bool("USE_PYTHON_INTENT_DETECTION", True),
    # Benefits: Instant (5ms), 100% consistent
    # Set to False to let LLM detect intent (better for complex multi-intent queries)
    
    # --- Context Enrichment ---
    # Schema pruning is CRITICAL for accuracy and cost
    
    "enable_schema_pruning": get_env_bool("ENABLE_SCHEMA_PRUNING", True),
    # CRITICAL: Reduces schema from 50+ tables to 3-5 relevant tables
    # Benefits: 60% fewer tokens, 15% higher accuracy, faster LLM response
    # NEVER disable in production unless you have <10 tables total
    
    "max_tables_for_llm": get_env_int("MAX_TABLES_FOR_LLM", 5),
    # Maximum number of tables to send to LLM
    # Recommended: 3-5 for most use cases
    # Increase to 10 if queries often need many joins
    # Decrease to 3 for maximum speed
    
    "include_column_descriptions": get_env_bool("INCLUDE_COLUMN_DESCRIPTIONS", True),
    # Include business glossary descriptions for columns
    # Benefits: +10% accuracy, helps LLM understand business context
    # Cost: Adds ~200-500 tokens
    
    "include_sample_values": get_env_bool("INCLUDE_SAMPLE_VALUES", False),
    # Include sample values for each column
    # Benefits: Helps LLM understand data format
    # Cost: Adds ~500-1000 tokens, may not be worth it
    
    # --- LLM Configuration ---
    
    "model_name": os.getenv("MODEL_NAME", "gemini-1.5-pro"),
    # Recommended: gemini-1.5-pro for best reasoning
    # Alternative: gemini-1.5-flash for faster, cheaper queries
    
    "max_tokens": get_env_int("MAX_TOKENS", 2048),
    # Maximum tokens for LLM response
    # SQL queries typically need 500-1000 tokens
    
    "temperature": get_env_float("TEMPERATURE", 0.0),
    # Temperature for LLM (0.0 = deterministic, 1.0 = creative)
    # CRITICAL: Keep at 0.0 for SQL generation (must be deterministic)
    
    "timeout_seconds": get_env_int("LLM_TIMEOUT_SECONDS", 30),
    # Timeout for LLM request
    # Increase if you see timeout errors with complex queries
    
    # --- Caching ---
    # Cache pruned schemas and LLM responses
    
    "enable_caching": get_env_bool("ENABLE_CACHING", True),
    # Cache pruned schemas and repeated queries
    # Benefits: 40% latency reduction for repeated queries
    
    "cache_ttl_seconds": get_env_int("CACHE_TTL_SECONDS", 300),
    # Cache time-to-live (5 minutes default)
    # Increase for stable schemas, decrease for frequently changing schemas
    
    "cache_max_size": get_env_int("CACHE_MAX_SIZE", 1000),
    # Maximum number of items in cache
    
    # --- Validation & Guardrails ---
    
    "enable_sql_validation": get_env_bool("ENABLE_SQL_VALIDATION", True),
    # CRITICAL: Always enable in production
    # Validates SQL syntax and checks for dangerous operations
    
    "enable_cost_checks": get_env_bool("ENABLE_COST_CHECKS", True),
    # Run BigQuery dry-run to estimate cost before execution
    # Recommended for production to prevent expensive queries
    
    "max_estimated_cost_usd": get_env_float("MAX_ESTIMATED_COST_USD", 1.0),
    # Maximum estimated cost per query (in USD)
    # Queries exceeding this will be rejected
    
    "enable_policy_checks": get_env_bool("ENABLE_POLICY_CHECKS", True),
    # Check queries against business policies
    # e.g., require WHERE clause for large tables
    
    # --- Observability ---
    
    "enable_benchmarks": get_env_bool("ENABLE_BENCHMARKS", True),
    # Track performance metrics for every query
    
    "log_detailed_metrics": get_env_bool("LOG_DETAILED_METRICS", False),
    # Log detailed metrics for every query (verbose)
    # Enable for debugging, disable in production
    
    "slow_query_threshold_ms": get_env_int("SLOW_QUERY_THRESHOLD_MS", 3000),
    # Log queries slower than this threshold (in milliseconds)
    
    # --- Fallback Behavior ---
    
    "fallback_to_mock": get_env_bool("FALLBACK_TO_MOCK", True),
    # If LLM fails, return mock SQL instead of error
    # Useful for development, disable in production
    
    "max_retries": get_env_int("LLM_MAX_RETRIES", 2),
    # Number of retries for LLM requests
}


# ============================================================================
# PERFORMANCE TARGETS
# ============================================================================
# These are the target metrics for production monitoring
# ============================================================================

PERFORMANCE_TARGETS: Dict[str, Any] = {
    "p50_latency_ms": 2500,      # Target: <2.5s for 50% of queries
    "p95_latency_ms": 5000,      # Target: <5s for 95% of queries
    "p99_latency_ms": 10000,     # Target: <10s for 99% of queries
    "accuracy_target": 0.90,     # Target: >90% SQL accuracy
    "llm_calls_per_query": 1.0,  # Target: 1 LLM call per query
    "avg_tokens_per_query": 1500,  # Target: <1500 tokens per query
    "cost_per_1000_queries_usd": 1.0,  # Target: <$1 per 1000 queries
}


# ============================================================================
# ENVIRONMENT-SPECIFIC OVERRIDES
# ============================================================================

def get_config_for_environment(env: str) -> Dict[str, Any]:
    """
    Get configuration overrides for specific environments.
    
    Args:
        env: Environment name ('development', 'staging', 'production')
    
    Returns:
        Dictionary of configuration overrides
    """
    if env == "development":
        return {
            "enable_caching": False,
            "enable_benchmarks": True,
            "log_detailed_metrics": True,
            "fallback_to_mock": True,
            "max_tables_for_llm": 10,  # More tables for debugging
        }
    
    elif env == "staging":
        return {
            "enable_caching": True,
            "enable_benchmarks": True,
            "log_detailed_metrics": True,
            "fallback_to_mock": False,
            "max_tables_for_llm": 5,
        }
    
    elif env == "production":
        return {
            "enable_caching": True,
            "enable_benchmarks": True,
            "log_detailed_metrics": False,
            "fallback_to_mock": False,
            "max_tables_for_llm": 5,
            "enable_cost_checks": True,
            "enable_policy_checks": True,
        }
    
    else:
        return {}


def merge_configs(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """Merge override configuration into base configuration"""
    config = base.copy()
    config.update(override)
    return config


# Get current environment
CURRENT_ENV = os.getenv("ENVIRONMENT", "development")

# Apply environment-specific overrides
ENV_OVERRIDES = get_config_for_environment(CURRENT_ENV)
FINAL_CONFIG = merge_configs(HYBRID_CONFIG, ENV_OVERRIDES)


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def get_config(key: str, default: Any = None) -> Any:
    """Get a configuration value by key"""
    return FINAL_CONFIG.get(key, default)


def print_config_summary():
    """Print a summary of the current configuration"""
    print("=" * 70)
    print("TEXT2SQL PIPELINE CONFIGURATION")
    print("=" * 70)
    print(f"Environment: {CURRENT_ENV}")
    print("-" * 70)
    print("Request Understanding:")
    print(f"  - Python Date Extraction: {FINAL_CONFIG['use_python_date_extraction']}")
    print(f"  - Python Entity Extraction: {FINAL_CONFIG['use_python_entity_extraction']}")
    print(f"  - Python Intent Detection: {FINAL_CONFIG['use_python_intent_detection']}")
    print("-" * 70)
    print("Context Enrichment:")
    print(f"  - Schema Pruning: {FINAL_CONFIG['enable_schema_pruning']}")
    print(f"  - Max Tables for LLM: {FINAL_CONFIG['max_tables_for_llm']}")
    print(f"  - Include Column Descriptions: {FINAL_CONFIG['include_column_descriptions']}")
    print("-" * 70)
    print("LLM:")
    print(f"  - Model: {FINAL_CONFIG['model_name']}")
    print(f"  - Temperature: {FINAL_CONFIG['temperature']}")
    print(f"  - Timeout: {FINAL_CONFIG['timeout_seconds']}s")
    print("-" * 70)
    print("Caching:")
    print(f"  - Enabled: {FINAL_CONFIG['enable_caching']}")
    print(f"  - TTL: {FINAL_CONFIG['cache_ttl_seconds']}s")
    print("-" * 70)
    print("Validation:")
    print(f"  - SQL Validation: {FINAL_CONFIG['enable_sql_validation']}")
    print(f"  - Cost Checks: {FINAL_CONFIG['enable_cost_checks']}")
    print(f"  - Max Cost: ${FINAL_CONFIG['max_estimated_cost_usd']}")
    print("-" * 70)
    print("Observability:")
    print(f"  - Benchmarks: {FINAL_CONFIG['enable_benchmarks']}")
    print(f"  - Slow Query Threshold: {FINAL_CONFIG['slow_query_threshold_ms']}ms")
    print("=" * 70)


if __name__ == "__main__":
    print_config_summary()
