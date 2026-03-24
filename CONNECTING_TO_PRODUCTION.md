# Production Deployment Guide - Text2SQL Platform

This guide shows exactly what to change to connect to real BigQuery and Vertex AI for production use.

---

##  Quick Reference: Files to Modify

| Component | File | What to Change | Priority |
|-----------|------|----------------|----------|
| **BigQuery Connection** | `services/executor/src/execution/bigquery_client.py` | Add credentials, project ID | 🔴 Critical |
| **Vertex AI LLM** | `services/orchestrator/src/llm/gemini_client.py` | Add project ID, model name | 🔴 Critical |
| **Schema Context** | `services/orchestrator/src/context/schema_context.py` | Enable real Data Catalog | 🟡 High |
| **Environment Config** | `services/orchestrator/src/config/settings.py` | All env variables | 🔴 Critical |
| **Prompt Templates** | `services/orchestrator/src/prompts/templates/system_prompt.py` | Optimize for your schema | 🟡 High |
| **Guardrails Policies** | `services/executor/src/guardrails/policies.py` | Add your business rules | 🟡 High |

---

## 1️⃣ BigQuery Connection (CRITICAL)

### File: `services/executor/src/execution/bigquery_client.py`

**What to Change:**

```python
# CURRENT (Mock Mode)
USE_MOCK_DATA = True

# CHANGE TO (Production Mode)
USE_MOCK_DATA = False
```

**Authentication Options:**

### Option A: Service Account Key File (Local Development)
```python
# In bigquery_client.py
from google.oauth2 import service_account

credentials = service_account.Credentials.from_service_account_file(
    "path/to/service-account-key.json",
    scopes=["https://www.googleapis.com/auth/cloud-platform"],
)

client = bigquery.Client(credentials=credentials, project="your-gcp-project-id")
```

### Option B: Application Default Credentials (Cloud Run / GCP)
```python
# In bigquery_client.py
client = bigquery.Client(project="your-gcp-project-id")
```

### Option C: Environment Variable
```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"
export BIGQUERY_PROJECT_ID="your-gcp-project-id"
```

```python
# In bigquery_client.py
client = bigquery.Client()
```

---

## 2️ Vertex AI Integration (CRITICAL)

### File: `services/orchestrator/src/llm/gemini_client.py`

**What to Change:**

```python
# CURRENT (Mock Mode)
USE_MOCK_LLM = True

# CHANGE TO (Production Mode)
USE_MOCK_LLM = False
```

**Configuration:**

```python
# In gemini_client.py or settings.py
VERTEX_AI_PROJECT_ID = "your-gcp-project-id"
VERTEX_AI_LOCATION = "us-central1"  # or your preferred region
MODEL_NAME = "gemini-1.5-pro"  # or "gemini-1.5-flash" for faster/cheaper
```

**Authentication:**

Same as BigQuery - uses Application Default Credentials on GCP.

---

## 3️⃣ Environment Variables (CRITICAL)

### File: `services/orchestrator/src/config/settings.py`

**Create a `.env` file:**

```bash
# .env (DO NOT COMMIT TO GIT)

# GCP Configuration
GCP_PROJECT_ID=your-gcp-project-id
GCP_LOCATION=us-central1

# BigQuery Configuration
BIGQUERY_PROJECT_ID=your-gcp-project-id
BIGQUERY_DATASET=your_dataset_name
USE_MOCK_DATA=false

# Vertex AI Configuration
VERTEX_AI_PROJECT_ID=your-gcp-project-id
VERTEX_AI_LOCATION=us-central1
MODEL_NAME=gemini-1.5-pro
USE_MOCK_LLM=false

# Security
ALLOWED_TABLES=expenses,employees,departments,budgets,vendors
MAX_ROWS_RETURNED=1000
QUERY_TIMEOUT_SECONDS=30

# Observability
LOG_LEVEL=INFO
ENABLE_TRACING=true
```

**Load in settings.py:**

```python
from dotenv import load_dotenv
load_dotenv()

GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "default-project")
BIGQUERY_PROJECT_ID = os.getenv("BIGQUERY_PROJECT_ID", GCP_PROJECT_ID)
VERTEX_AI_PROJECT_ID = os.getenv("VERTEX_AI_PROJECT_ID", GCP_PROJECT_ID)
USE_MOCK_DATA = os.getenv("USE_MOCK_DATA", "false").lower() == "true"
USE_MOCK_LLM = os.getenv("USE_MOCK_LLM", "false").lower() == "true"
```

---

## 4️⃣ Schema Context (HIGH PRIORITY)

### File: `services/orchestrator/src/context/schema_context.py`

**For Real BigQuery Schema:**

```python
# CURRENT (Mock Tables)
tables = self._get_mock_tables()

# CHANGE TO (Real BigQuery)
tables = self._get_real_bigquery_schema()
```

**Implementation:**

```python
def _get_real_bigquery_schema(self) -> List[TableSchema]:
    """Fetch schema from real BigQuery tables."""
    from google.cloud import bigquery
    
    client = bigquery.Client(project=settings.BIGQUERY_PROJECT_ID)
    dataset_id = settings.BIGQUERY_DATASET
    
    tables = []
    for table in client.list_tables(dataset_id):
        table_schema = client.get_table(table)
        
        columns = []
        for field in table_schema.schema:
            columns.append({
                "name": field.name,
                "type": field.field_type,
                "description": field.description or "",
                "mode": field.mode  # NULLABLE, REQUIRED, REPEATED
            })
        
        tables.append({
            "table_name": table_schema.table_id,
            "dataset": table_schema.dataset_id,
            "columns": columns,
            "row_count": table_schema.num_rows,
            "description": table_schema.description or ""
        })
    
    return tables
```

**For Data Catalog / Dataplex (Enterprise):**

```python
from google.cloud import datacatalog_v1

def _get_data_catalog_schema(self) -> List[TableSchema]:
    """Fetch schema and metadata from Data Catalog."""
    client = datacatalog_v1.DataCatalogClient()
    
    # Search for entries in your project
    request = datacatalog_v1.SearchCatalogRequest(
        scope=datacatalog_v1.SearchCatalogRequest.Scope(
            include_project_ids=[settings.GCP_PROJECT_ID]
        ),
        query="type:table"
    )
    
    # Process results...
```

---

## 5️⃣ Prompt Templates (HIGH PRIORITY)

### File: `services/orchestrator/src/prompts/templates/system_prompt.py`

**Optimize for Your Schema:**

```python
# Add your actual table schemas and business rules
SYSTEM_PROMPT = """
You are a SQL expert assistant for expense forecasting.

AVAILABLE TABLES:
{schema_context}

BUSINESS RULES:
- All expense amounts are in USD
- Fiscal year starts October 1st
- Department codes: HR=001, ENG=002, SALES=003, etc.
- Expense categories: Travel, Equipment, Software, Office, Training

QUERY GUIDELINES:
- Always use DATE_TRUNC for time grouping
- Filter out cancelled expenses (status != 'cancelled')
- Use COALESCE for null handling
- Include comments explaining complex logic

RESPONSE FORMAT:
Return valid BigQuery Standard SQL only.
"""
```

---

## 6️⃣ Guardrails Policies (HIGH PRIORITY)

### File: `services/executor/src/guardrails/policies.py`

**Add Your Business Rules:**

```python
ALLOWED_OPERATIONS = ["SELECT"]
DENIED_OPERATIONS = ["INSERT", "UPDATE", "DELETE", "DROP", "TRUNCATE", "ALTER"]

# Add your table-level access control
TABLE_ACCESS_POLICY = {
    "expenses": {"allowed": True, "requires_approval": False},
    "employees": {"allowed": True, "requires_approval": True, "fields_to_mask": ["ssn", "salary"]},
    "budgets": {"allowed": True, "requires_approval": False},
    "sensitive_data": {"allowed": False, "reason": "PII restricted"}
}

# Add cost controls
COST_POLICY = {
    "max_bytes_billed": 10 * 1024 * 1024 * 1024,  # 10 GB
    "max_slot_ms": 100000,
    "deny_cross_dataset_joins": True
}
```

---

## 7️⃣ Required GCP APIs & Permissions

### Enable These APIs:

```bash
gcloud services enable bigquery.googleapis.com
gcloud services enable aiplatform.googleapis.com
gcloud services enable datacatalog.googleapis.com
gcloud services enable secretmanager.googleapis.com
```

### Service Account Permissions:

```bash
# Create service account
gcloud iam service-accounts create text2sql-sa \
    --display-name="Text2SQL Service Account"

# Grant permissions
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:text2sql-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/bigquery.user"

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:text2sql-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/aiplatform.user"

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:text2sql-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/datacatalog.viewer"
```

---

## 8️⃣ Testing Checklist

### Before Production:

- [ ] BigQuery connection works (run test query)
- [ ] Vertex AI returns responses (test prompt)
- [ ] Schema extraction returns all tables
- [ ] Guardrails block dangerous queries
- [ ] Cost estimates are accurate
- [ ] Error handling works (timeouts, rate limits)
- [ ] Logging captures all queries
- [ ] Authentication is secure

### Test Commands:

```bash
# Test BigQuery connection
python -c "from google.cloud import bigquery; print(bigquery.Client().query('SELECT 1').result())"

# Test Vertex AI
python -c "from vertexai.generative_models import GenerativeModel; print(GenerativeModel('gemini-1.5-pro').generate_content('Hello'))"

# Test your pipeline
curl -X POST http://localhost:8080/api/chat \
    -H "Content-Type: application/json" \
    -d '{"query": "Show me total expenses by department last month"}'
```

---

## 9️⃣ Deployment to Cloud Run

### Build and Deploy Orchestrator:

```bash
cd services/orchestrator

# Build container
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/text2sql-orchestrator

# Deploy to Cloud Run
gcloud run deploy text2sql-orchestrator \
    --image gcr.io/YOUR_PROJECT_ID/text2sql-orchestrator \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars="GCP_PROJECT_ID=YOUR_PROJECT_ID,USE_MOCK_DATA=false,USE_MOCK_LLM=false"
```

### Build and Deploy Executor:

```bash
cd services/executor

# Build container
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/text2sql-executor

# Deploy to Cloud Run
gcloud run deploy text2sql-executor \
    --image gcr.io/YOUR_PROJECT_ID/text2sql-executor \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated
```

---

## 🔟 Monitoring & Observability

### Add to `services/orchestrator/src/observability/tracing.py`:

```python
from opentelemetry import trace
from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter

# Initialize for GCP
trace.set_tracer_provider(
    TracerProvider(
        resource=Resource.create({"service.name": "text2sql-orchestrator"})
    )
)
trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(CloudTraceSpanExporter())
)
```

### Key Metrics to Track:

| Metric | Where | Alert Threshold |
|--------|-------|-----------------|
| Query Latency | Cloud Monitoring | > 5 seconds |
| LLM Response Time | Cloud Monitoring | > 10 seconds |
| Error Rate | Cloud Logging | > 1% |
| Cost per Query | BigQuery Audit Logs | > $0.10 |
| Guardrail Blocks | Custom Metric | Any spike |

---

## 📞 Support & Troubleshooting

### Common Issues:

| Issue | Solution |
|-------|----------|
| "Permission denied" | Check service account has correct IAM roles |
| "Model not found" | Enable Vertex AI API, check region |
| "Dataset not found" | Verify BIGQUERY_DATASET env variable |
| "Quota exceeded" | Request quota increase or optimize queries |
| "Timeout" | Increase QUERY_TIMEOUT_SECONDS, optimize SQL |

### Useful Commands:

```bash
# Check service account permissions
gcloud iam service-accounts test-iam-policy text2sql-sa@PROJECT.iam.gserviceaccount.com

# View Cloud Run logs
gcloud run services logs read text2sql-orchestrator --region us-central1

# Check BigQuery costs
bq query --use_legacy_sql=false "SELECT * FROM \`region-us.INFORMATION_SCHEMA.JOBS_BY_PROJECT\` WHERE creation_time > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 DAY)"
```

---

## 📋 Summary: Production Checklist

### Code Changes:
- [ ] Set `USE_MOCK_DATA = false` in bigquery_client.py
- [ ] Set `USE_MOCK_LLM = false` in gemini_client.py
- [ ] Update `settings.py` with real GCP project IDs
- [ ] Configure real BigQuery dataset in schema_context.py
- [ ] Update prompt templates with your actual schema
- [ ] Add business-specific guardrails in policies.py

### GCP Setup:
- [ ] Create service account with proper IAM roles
- [ ] Enable required APIs (BigQuery, Vertex AI, Data Catalog)
- [ ] Set up environment variables or Secret Manager
- [ ] Configure VPC if needed for private access

### Testing:
- [ ] Test BigQuery connection
- [ ] Test Vertex AI responses
- [ ] Test end-to-end query flow
- [ ] Test guardrails block dangerous queries
- [ ] Load test with concurrent requests

### Deployment:
- [ ] Build Docker images
- [ ] Deploy to Cloud Run
- [ ] Set up Cloud Endpoints (optional)
- [ ] Configure monitoring and alerts
- [ ] Set up log retention policies

---

For questions, refer to:
- BigQuery Python Client: https://googleapis.dev/python/bigquery/latest/
- Vertex AI SDK: https://googleapis.dev/python/aiplatform/latest/
- Cloud Run Docs: https://cloud.google.com/run/docs
