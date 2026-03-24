"""
BigQuery Client - Production Ready
Supports both mock mode (for development) and real BigQuery (for production)

To enable production mode:
1. Set USE_MOCK_DATA = False
2. Configure authentication (see CONNECTING_TO_PRODUCTION.md)
3. Set environment variables: BIGQUERY_PROJECT_ID, BIGQUERY_DATASET
"""

import os
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import json

# Mock data for development/testing
MOCK_QUERY_RESULTS = {
    "expenses_by_department": [
        {"department": "Engineering", "total_expenses": 125000.50, "transaction_count": 342},
        {"department": "Sales", "total_expenses": 89000.25, "transaction_count": 256},
        {"department": "Marketing", "total_expenses": 67500.00, "transaction_count": 189},
        {"department": "HR", "total_expenses": 34000.75, "transaction_count": 98},
    ],
    "monthly_trend": [
        {"month": "2024-01", "total": 450000.00},
        {"month": "2024-02", "total": 478000.00},
        {"month": "2024-03", "total": 512000.00},
        {"month": "2024-04", "total": 489000.00},
        {"month": "2024-05", "total": 534000.00},
        {"month": "2024-06", "total": 567000.00},
    ]
}

# ============================================
# CONFIGURATION - CHANGE THESE FOR PRODUCTION
# ============================================

# Set to False to use real BigQuery
USE_MOCK_DATA = os.getenv("USE_MOCK_DATA", "true").lower() == "true"

# GCP Configuration
GCP_PROJECT_ID = os.getenv("BIGQUERY_PROJECT_ID", os.getenv("GCP_PROJECT_ID", "your-gcp-project-id"))
BIGQUERY_DATASET = os.getenv("BIGQUERY_DATASET", "expense_forecasting")

# Query limits
MAX_ROWS_RETURNED = int(os.getenv("MAX_ROWS_RETURNED", "1000"))
QUERY_TIMEOUT_SECONDS = int(os.getenv("QUERY_TIMEOUT_SECONDS", "30"))

# ============================================
# BIGQUERY CLIENT
# ============================================

class BigQueryClient:
    """
    Production-ready BigQuery client with mock fallback.
    
    Usage:
        # Development (mock)
        client = BigQueryClient()
        
        # Production (real BigQuery)
        # Set USE_MOCK_DATA = False and configure authentication
        client = BigQueryClient()
    """
    
    def __init__(
        self,
        project_id: Optional[str] = None,
        dataset: Optional[str] = None,
        use_mock: Optional[bool] = None
    ):
        self.project_id = project_id or GCP_PROJECT_ID
        self.dataset = dataset or BIGQUERY_DATASET
        self.use_mock = use_mock if use_mock is not None else USE_MOCK_DATA
        
        self._client = None
        if not self.use_mock:
            self._initialize_real_client()
    
    def _initialize_real_client(self):
        """Initialize real BigQuery client with proper authentication."""
        try:
            from google.cloud import bigquery
            from google.auth.exceptions import DefaultCredentialsError
            
            # Try to create client with default credentials
            # Works automatically on Cloud Run, GCE, GKE with proper service account
            try:
                self._client = bigquery.Client(project=self.project_id)
                print(f"✓ BigQuery client initialized for project: {self.project_id}")
            except DefaultCredentialsError:
                print("⚠ Default credentials not found. Using mock mode.")
                print("💡 Set GOOGLE_APPLICATION_CREDENTIALS or run on GCP")
                self.use_mock = True
                self._client = None
                
        except ImportError:
            print("⚠ google-cloud-bigquery not installed. Using mock mode.")
            print("💡 Install with: pip install google-cloud-bigquery")
            self.use_mock = True
            self._client = None
    
    def execute_query(
        self,
        query: str,
        params: Optional[Dict[str, Any]] = None,
        dry_run: bool = False
    ) -> Dict[str, Any]:
        """
        Execute a BigQuery SQL query.
        
        Args:
            query: SQL query string
            params: Query parameters for parameterized queries
            dry_run: If True, validate query without executing
            
        Returns:
            Dictionary with results, metadata, and statistics
        """
        start_time = datetime.now()
        
        if self.use_mock:
            return self._execute_mock_query(query, start_time)
        
        return self._execute_real_query(query, params, dry_run, start_time)
    
    def _execute_mock_query(
        self,
        query: str,
        start_time: datetime
    ) -> Dict[str, Any]:
        """Execute mock query for development/testing."""
        query_lower = query.lower()
        
        # Determine mock result based on query content
        if "department" in query_lower and ("sum" in query_lower or "total" in query_lower or "group" in query_lower):
            rows = MOCK_QUERY_RESULTS["expenses_by_department"]
        elif "month" in query_lower or "trend" in query_lower or "date_trunc" in query_lower:
            rows = MOCK_QUERY_RESULTS["monthly_trend"]
        else:
            # Generic mock result
            rows = [
                {"id": 1, "name": "Sample Result", "value": 100.0},
                {"id": 2, "name": "Another Result", "value": 200.0},
            ]
        
        end_time = datetime.now()
        execution_time_ms = (end_time - start_time).total_seconds() * 1000
        
        return {
            "success": True,
            "rows": rows,
            "row_count": len(rows),
            "schema": self._infer_schema(rows) if rows else [],
            "statistics": {
                "execution_time_ms": execution_time_ms,
                "bytes_processed": 0,
                "slot_ms": 0,
                "estimated_cost_usd": 0.0,
            },
            "metadata": {
                "query": query,
                "timestamp": start_time.isoformat(),
                "mock_mode": True,
                "project_id": self.project_id,
                "dataset": self.dataset,
            }
        }
    
    def _execute_real_query(
        self,
        query: str,
        params: Optional[Dict[str, Any]],
        dry_run: bool,
        start_time: datetime
    ) -> Dict[str, Any]:
        """Execute real BigQuery query."""
        from google.cloud import bigquery
        from google.cloud.exceptions import BadRequest, Forbidden, NotFound
        
        try:
            # Configure query job
            job_config = bigquery.QueryJobConfig(
                default_dataset=f"{self.project_id}.{self.dataset}",
                maximum_bytes_billed=10 * 1024 * 1024 * 1024,  # 10 GB limit
                use_query_cache=True,
                labels={"source": "text2sql-platform"},
            )
            
            # Add query parameters if provided
            if params:
                job_config.query_parameters = [
                    bigquery.ScalarQueryParameter(key, self._get_param_type(value), value)
                    for key, value in params.items()
                ]
            
            # Dry run - validate query without executing
            if dry_run:
                job_config.dry_run = True
                try:
                    query_job = self._client.query(query, job_config=job_config)
                    query_job.result()  # Wait for completion
                    
                    return {
                        "success": True,
                        "dry_run": True,
                        "valid": True,
                        "statistics": {
                            "estimated_bytes_processed": query_job.total_bytes_processed,
                            "estimated_cost_usd": self._calculate_cost(query_job.total_bytes_processed),
                        },
                        "metadata": {
                            "query": query,
                            "timestamp": start_time.isoformat(),
                            "project_id": self.project_id,
                        }
                    }
                except BadRequest as e:
                    return {
                        "success": False,
                        "dry_run": True,
                        "valid": False,
                        "error": str(e),
                        "error_type": "invalid_sql"
                    }
            
            # Execute real query
            query_job = self._client.query(query, job_config=job_config)
            
            # Wait for completion with timeout
            try:
                results = query_job.result(timeout=QUERY_TIMEOUT_SECONDS)
            except Exception as e:
                if "timeout" in str(e).lower():
                    return {
                        "success": False,
                        "error": f"Query timeout after {QUERY_TIMEOUT_SECONDS} seconds",
                        "error_type": "timeout"
                    }
                raise
            
            # Convert results to list of dictionaries
            rows = []
            for row in results:
                rows.append(dict(row.items()))
            
            # Limit rows if needed
            if len(rows) > MAX_ROWS_RETURNED:
                rows = rows[:MAX_ROWS_RETURNED]
            
            end_time = datetime.now()
            execution_time_ms = (end_time - start_time).total_seconds() * 1000
            
            return {
                "success": True,
                "rows": rows,
                "row_count": len(rows),
                "schema": [
                    {"name": field.name, "type": field.field_type}
                    for field in results.schema
                ],
                "statistics": {
                    "execution_time_ms": execution_time_ms,
                    "bytes_processed": query_job.total_bytes_processed,
                    "slot_ms": query_job.slot_millis,
                    "estimated_cost_usd": self._calculate_cost(query_job.total_bytes_processed),
                    "cache_hit": query_job.cache_hit,
                },
                "metadata": {
                    "query": query,
                    "timestamp": start_time.isoformat(),
                    "project_id": self.project_id,
                    "dataset": self.dataset,
                    "job_id": query_job.job_id,
                    "mock_mode": False,
                }
            }
            
        except BadRequest as e:
            return {
                "success": False,
                "error": str(e),
                "error_type": "invalid_sql"
            }
        except Forbidden as e:
            return {
                "success": False,
                "error": "Permission denied. Check service account permissions.",
                "error_type": "permission_denied"
            }
        except NotFound as e:
            return {
                "success": False,
                "error": f"Table or dataset not found: {str(e)}",
                "error_type": "not_found"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "error_type": "unknown"
            }
    
    def get_table_schema(self, table_name: str) -> Dict[str, Any]:
        """Get schema for a specific table."""
        if self.use_mock:
            return self._get_mock_table_schema(table_name)
        
        try:
            from google.cloud import bigquery
            
            table_id = f"{self.project_id}.{self.dataset}.{table_name}"
            table = self._client.get_table(table_id)
            
            columns = []
            for field in table.schema:
                columns.append({
                    "name": field.name,
                    "type": field.field_type,
                    "mode": field.mode,
                    "description": field.description or "",
                })
            
            return {
                "success": True,
                "table_name": table_name,
                "dataset": self.dataset,
                "columns": columns,
                "row_count": table.num_rows,
                "description": table.description or "",
                "created": table.created.isoformat() if table.created else None,
                "modified": table.modified.isoformat() if table.modified else None,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "table_name": table_name,
            }
    
    def list_tables(self) -> List[str]:
        """List all tables in the dataset."""
        if self.use_mock:
            return ["expenses", "employees", "departments", "budgets", "vendors"]
        
        try:
            from google.cloud import bigquery
            
            tables = []
            for table in self._client.list_tables(f"{self.project_id}.{self.dataset}"):
                tables.append(table.table_id)
            
            return tables
        except Exception as e:
            print(f"Error listing tables: {e}")
            return []
    
    def _get_mock_table_schema(self, table_name: str) -> Dict[str, Any]:
        """Get mock schema for development."""
        mock_schemas = {
            "expenses": {
                "success": True,
                "table_name": "expenses",
                "columns": [
                    {"name": "expense_id", "type": "STRING", "mode": "REQUIRED"},
                    {"name": "employee_id", "type": "STRING", "mode": "REQUIRED"},
                    {"name": "department_id", "type": "STRING", "mode": "REQUIRED"},
                    {"name": "amount", "type": "FLOAT", "mode": "REQUIRED"},
                    {"name": "category", "type": "STRING", "mode": "NULLABLE"},
                    {"name": "expense_date", "type": "DATE", "mode": "REQUIRED"},
                    {"name": "description", "type": "STRING", "mode": "NULLABLE"},
                    {"name": "status", "type": "STRING", "mode": "REQUIRED"},
                    {"name": "created_at", "type": "TIMESTAMP", "mode": "REQUIRED"},
                ],
                "row_count": 50000,
            },
            "employees": {
                "success": True,
                "table_name": "employees",
                "columns": [
                    {"name": "employee_id", "type": "STRING", "mode": "REQUIRED"},
                    {"name": "name", "type": "STRING", "mode": "REQUIRED"},
                    {"name": "email", "type": "STRING", "mode": "REQUIRED"},
                    {"name": "department_id", "type": "STRING", "mode": "REQUIRED"},
                    {"name": "hire_date", "type": "DATE", "mode": "REQUIRED"},
                    {"name": "salary", "type": "FLOAT", "mode": "NULLABLE"},
                ],
                "row_count": 500,
            },
        }
        
        return mock_schemas.get(table_name, {
            "success": False,
            "error": f"Table {table_name} not found in mock data"
        })
    
    def _infer_schema(self, rows: List[Dict]) -> List[Dict]:
        """Infer schema from result rows."""
        if not rows:
            return []
        
        schema = []
        for key, value in rows[0].items():
            if isinstance(value, int):
                field_type = "INTEGER"
            elif isinstance(value, float):
                field_type = "FLOAT"
            elif isinstance(value, bool):
                field_type = "BOOLEAN"
            elif isinstance(value, str):
                field_type = "STRING"
            else:
                field_type = "STRING"
            
            schema.append({"name": key, "type": field_type})
        
        return schema
    
    def _get_param_type(self, value: Any) -> str:
        """Determine BigQuery parameter type from Python value."""
        if isinstance(value, int):
            return "INT64"
        elif isinstance(value, float):
            return "FLOAT64"
        elif isinstance(value, bool):
            return "BOOL"
        elif isinstance(value, str):
            return "STRING"
        else:
            return "STRING"
    
    def _calculate_cost(self, bytes_processed: int) -> float:
        """Calculate estimated query cost in USD."""
        # BigQuery pricing: $5 per TB after first 1 TB free per month
        bytes_per_tb = 1024 ** 4
        tb_processed = bytes_processed / bytes_per_tb
        return round(tb_processed * 5.0, 6)


# Convenience function for quick usage
def execute_query(query: str, **kwargs) -> Dict[str, Any]:
    """Execute a query with default client settings."""
    client = BigQueryClient()
    return client.execute_query(query, **kwargs)


if __name__ == "__main__":
    # Test the client
    print("Testing BigQuery Client...")
    print(f"Mode: {'MOCK' if USE_MOCK_DATA else 'PRODUCTION'}")
    print(f"Project: {GCP_PROJECT_ID}")
    print(f"Dataset: {BIGQUERY_DATASET}")
    print()
    
    client = BigQueryClient()
    
    # Test query
    result = client.execute_query("SELECT * FROM expenses LIMIT 5")
    
    if result["success"]:
        print("✓ Query executed successfully")
        print(f"Rows returned: {result['row_count']}")
        if result["rows"]:
            print(f"First row: {result['rows'][0]}")
        print(f"Execution time: {result['statistics']['execution_time_ms']:.2f}ms")
        if not result["metadata"]["mock_mode"]:
            print(f"Bytes processed: {result['statistics']['bytes_processed']:,}")
            print(f"Estimated cost: ${result['statistics']['estimated_cost_usd']:.6f}")
    else:
        print(f"✗ Query failed: {result.get('error', 'Unknown error')}")
