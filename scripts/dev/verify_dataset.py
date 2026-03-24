#!/usr/bin/env python3
"""
Dataset Verification Script

This script verifies that the Text2SQL platform can successfully
connect to and discover your real BigQuery dataset.

Usage:
    python scripts/dev/verify_dataset.py

Environment variables required:
    - GCP_PROJECT_ID
    - BIGQUERY_DATASET
    - USE_MOCK_CONTEXT=false
"""

import os
import sys
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'services', 'orchestrator', 'src'))

def print_header(text: str):
    """Print formatted header."""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)

def print_success(text: str):
    """Print success message."""
    print(f"✅ {text}")

def print_warning(text: str):
    """Print warning message."""
    print(f"⚠️  {text}")

def print_error(text: str):
    """Print error message."""
    print(f"❌ {text}")

def verify_environment():
    """Verify environment variables are set."""
    print_header("STEP 1: Verifying Environment Configuration")
    
    env_vars = {
        'GCP_PROJECT_ID': os.getenv('GCP_PROJECT_ID'),
        'BIGQUERY_DATASET': os.getenv('BIGQUERY_DATASET'),
        'USE_MOCK_CONTEXT': os.getenv('USE_MOCK_CONTEXT', 'true'),
        'GOOGLE_APPLICATION_CREDENTIALS': os.getenv('GOOGLE_APPLICATION_CREDENTIALS'),
    }
    
    all_good = True
    
    for var, value in env_vars.items():
        if value:
            if var == 'GOOGLE_APPLICATION_CREDENTIALS':
                # Check if file exists
                if os.path.exists(value):
                    print_success(f"{var}: {value}")
                else:
                    print_warning(f"{var}: File not found - {value}")
                    print_warning("   Will try Application Default Credentials instead")
            elif var == 'USE_MOCK_CONTEXT' and value.lower() == 'true':
                print_warning(f"{var}: {value} (Set to 'false' for real data)")
            else:
                print_success(f"{var}: {value}")
        else:
            print_error(f"{var}: Not set")
            all_good = False
    
    return all_good

def verify_bigquery_connection():
    """Verify BigQuery connection and list tables."""
    print_header("STEP 2: Testing BigQuery Connection")
    
    try:
        from google.cloud import bigquery
        print_success("BigQuery library imported")
    except ImportError:
        print_error("BigQuery library not installed. Run: pip install google-cloud-bigquery")
        return False
    
    project_id = os.getenv('GCP_PROJECT_ID')
    dataset_id = os.getenv('BIGQUERY_DATASET')
    
    if not project_id or not dataset_id:
        print_error("GCP_PROJECT_ID and BIGQUERY_DATASET must be set")
        return False
    
    try:
        print(f"\nConnecting to BigQuery project: {project_id}")
        client = bigquery.Client(project=project_id)
        print_success("BigQuery client initialized")
        
        # Test connection by listing tables
        dataset_ref = f"{project_id}.{dataset_id}"
        print(f"\nFetching tables from dataset: {dataset_ref}")
        
        tables = list(client.list_tables(dataset_ref))
        
        if not tables:
            print_warning(f"No tables found in dataset {dataset_ref}")
            print_warning("Check that the dataset exists and contains tables")
            return False
        
        print_success(f"Found {len(tables)} tables")
        
        # Display table details
        print("\n📊 Tables in your dataset:")
        print("-" * 70)
        
        for i, table in enumerate(tables[:10], 1):  # Show first 10
            table_obj = client.get_table(table)
            num_columns = len(table_obj.schema)
            num_rows = table_obj.num_rows or 0
            
            print(f"\n{i}. {table.table_id}")
            print(f"   Columns: {num_columns}")
            print(f"   Rows: {num_rows:,}")
            
            if table_obj.description:
                print(f"   Description: {table_obj.description[:100]}")
            
            # Show first 5 columns
            print(f"   Columns preview:")
            for field in table_obj.schema[:5]:
                nullable = "NULL" if field.mode != "REQUIRED" else "NOT NULL"
                desc = f" - {field.description[:50]}" if field.description else ""
                print(f"     • {field.name} ({field.field_type}) [{nullable}]{desc}")
            
            if len(table_obj.schema) > 5:
                print(f"     ... and {len(table_obj.schema) - 5} more columns")
        
        if len(tables) > 10:
            print(f"\n   ... and {len(tables) - 10} more tables")
        
        return True
        
    except Exception as e:
        print_error(f"Failed to connect to BigQuery: {str(e)}")
        print("\nTroubleshooting tips:")
        print("1. Check that GOOGLE_APPLICATION_CREDENTIALS is set correctly")
        print("2. Verify service account has BigQuery permissions:")
        print("   gcloud projects add-iam-policy-binding PROJECT_ID \\")
        print("     --member='serviceAccount:YOUR_SA@PROJECT_ID.iam.gserviceaccount.com' \\")
        print("     --role='roles/bigquery.dataViewer'")
        print("3. Test with gcloud:")
        print(f"   gcloud bigquery datasets describe {dataset_id} --project={project_id}")
        return False

def verify_schema_context_builder():
    """Test the SchemaContextBuilder with real data."""
    print_header("STEP 3: Testing Schema Context Builder")
    
    try:
        from context.schema_context import SchemaContextBuilder
        print_success("SchemaContextBuilder imported")
    except Exception as e:
        print_error(f"Failed to import SchemaContextBuilder: {str(e)}")
        return False
    
    try:
        # Force production mode
        builder = SchemaContextBuilder(
            project_id=os.getenv('GCP_PROJECT_ID'),
            dataset=os.getenv('BIGQUERY_DATASET'),
            use_mock=False
        )
        
        print("\nBuilding schema context from BigQuery...")
        start_time = datetime.now()
        context = builder.build()
        build_time = (datetime.now() - start_time).total_seconds()
        
        print_success(f"Schema context built in {build_time:.2f}s")
        
        print(f"\n📈 Schema Statistics:")
        print(f"   Tables: {len(context.tables)}")
        print(f"   Relationships detected: {len(context.relationships)}")
        print(f"   Business terms: {len(context.business_terms)}")
        
        if context.tables:
            print(f"\n📋 First 3 tables:")
            for table in context.tables[:3]:
                print(f"\n   • {table.table_name}")
                print(f"     Columns: {len(table.columns)}")
                print(f"     Row count: {table.row_count:,}")
                if table.description:
                    print(f"     Description: {table.description[:80]}")
        
        # Test schema pruning
        print(f"\n🔍 Testing Schema Pruning:")
        test_entities = ['user', 'order', 'product', 'customer', 'expense']
        
        for entity in test_entities:
            pruned = builder.prune_schema(entities=[entity], max_tables=3)
            num_tables = len(pruned.get('tables', []))
            if num_tables > 0:
                table_names = [t['name'] for t in pruned['tables']]
                print(f"   Entity '{entity}' → {num_tables} tables: {', '.join(table_names)}")
        
        return True
        
    except Exception as e:
        print_error(f"SchemaContextBuilder test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_sample_queries():
    """Test sample queries to verify the pipeline works."""
    print_header("STEP 4: Testing Sample Queries (Mock LLM)")
    
    try:
        from context.schema_context import SchemaContextBuilder
        from pipelines.text2sql_pipeline import Text2SQLPipeline
        from prompts.prompt_builder import PromptBuilder
        print_success("All pipeline components imported")
    except Exception as e:
        print_error(f"Failed to import pipeline components: {str(e)}")
        return False
    
    try:
        # Initialize components
        schema_builder = SchemaContextBuilder(
            project_id=os.getenv('GCP_PROJECT_ID'),
            dataset=os.getenv('BIGQUERY_DATASET'),
            use_mock=False
        )
        
        prompt_builder = PromptBuilder()
        
        # Create pipeline without LLM (just test preprocessing)
        pipeline = Text2SQLPipeline(
            schema_context=schema_builder,
            prompt_builder=prompt_builder,
            gemini_client=None  # No LLM for this test
        )
        
        # Test query understanding (Python-only part)
        test_queries = [
            "Show me total revenue last month",
            "Top 10 customers by spend",
            "List all users created this week",
            "Count orders by status",
        ]
        
        print("\nTesting query understanding (Python preprocessing):")
        print("-" * 70)
        
        for query in test_queries:
            print(f"\nQuery: '{query}'")
            
            # Test understanding (no LLM)
            understanding = pipeline._understand_request_hybrid(query)
            
            print(f"   Intent: {understanding['intent']}")
            print(f"   Entities: {', '.join(understanding['entities']) if understanding['entities'] else 'None'}")
            print(f"   Metrics: {', '.join(understanding['metrics']) if understanding['metrics'] else 'None'}")
            if understanding['time_range']:
                print(f"   Time range: {understanding['time_range']['period']} ({understanding['time_range']['start_date']} to {understanding['time_range']['end_date']})")
            print(f"   Ambiguity score: {understanding['ambiguity_score']:.2f}")
        
        print_success("Query understanding tests passed")
        return True
        
    except Exception as e:
        print_error(f"Pipeline test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def generate_report(success_count: int, total_tests: int):
    """Generate final report."""
    print_header("VERIFICATION REPORT")
    
    print(f"\nTests passed: {success_count}/{total_tests}")
    
    if success_count == total_tests:
        print_success("🎉 All verification tests passed!")
        print("\nYour dataset is ready for use with the Text2SQL platform.")
        print("\nNext steps:")
        print("1. Start the orchestrator: cd services/orchestrator && python src/main.py")
        print("2. Start the frontend: npm run dev")
        print("3. Open http://localhost:5173 and start asking questions!")
    elif success_count >= total_tests - 1:
        print_warning("⚠️  Most tests passed. Check warnings above.")
        print("\nThe platform should work, but review any warnings.")
    else:
        print_error("❌ Some tests failed. Please fix the issues above.")
        print("\nRefer to docs/REAL_WORLD_DATASET_GUIDE.md for troubleshooting.")
    
    print("\n" + "=" * 70)

def main():
    """Run all verification tests."""
    print("\n" + "=" * 70)
    print("  Text2SQL Platform - Dataset Verification")
    print("=" * 70)
    print(f"\nTimestamp: {datetime.now().isoformat()}")
    
    success_count = 0
    total_tests = 4
    
    # Test 1: Environment
    if verify_environment():
        success_count += 1
    
    # Test 2: BigQuery Connection
    if verify_bigquery_connection():
        success_count += 1
    
    # Test 3: Schema Context Builder
    if verify_schema_context_builder():
        success_count += 1
    
    # Test 4: Sample Queries
    if test_sample_queries():
        success_count += 1
    
    # Generate report
    generate_report(success_count, total_tests)
    
    return 0 if success_count == total_tests else 1

if __name__ == "__main__":
    sys.exit(main())
