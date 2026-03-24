# Production Deployment Guide

## Quick Start: Connecting to Real BigQuery & Vertex AI

### 1. Set Environment Variables

Create a `.env` file in each service directory:

**services/orchestrator/.env:**
```bash
# GCP Configuration
GCP_PROJECT_ID=your-gcp-project-id
GCP_LOCATION=us-central1

# BigQuery
BIGQUERY_PROJECT_ID=your-gcp-project-id
BIGQUERY_DATASET=your_dataset_name
USE_MOCK_CONTEXT=false

# Vertex AI
VERTEX_AI_PROJECT_ID=your-gcp-project-id
VERTEX_AI_LOCATION=us-central1
MODEL_NAME=gemini-1.5-pro
USE_MOCK_LLM=false

# Optional: Data Catalog
ENABLE_DATA_CATALOG=true

# Security
ALLOWED_TABLES=expenses,employees,departments,budgets
MAX_ROWS_RETURNED=1000
QUERY_TIMEOUT_SECONDS=30

# API Configuration
PORT=8080
HOST=0.0.0.0
```

**services/executor/.env:**
```bash
# GCP Configuration
GCP_PROJECT_ID=your-gcp-project-id

# BigQuery
BIGQUERY_PROJECT_ID=your-gcp-project-id
BIGQUERY_DATASET=your_dataset_name
USE_MOCK_DATA=false

# Security
ALLOWED_TABLES=expenses,employees,departments,budgets
MAX_ROWS_RETURNED=1000
QUERY_TIMEOUT_SECONDS=30

# API Configuration
PORT=8081
HOST=0.0.0.0
```

### 2. Authenticate with GCP

**Option A: Local Development with Service Account**
```bash
# Download service account key from GCP Console
# IAM & Admin → Service Accounts → Create Key (JSON)

# Set environment variable
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"
```

**Option B: On GCP (Cloud Run, GKE, GCE)**
No action needed - uses attached service account automatically.

### 3. Enable Required APIs

```bash
gcloud services enable \
    bigquery.googleapis.com \
    aiplatform.googleapis.com \
    datacatalog.googleapis.com \
    secretmanager.googleapis.com \
    cloudresourcemanager.googleapis.com
```

### 4. Grant Service Account Permissions

```bash
# Create service account
gcloud iam service-accounts create text2sql-sa \
    --display-name="Text2SQL Service Account"

# Grant BigQuery permissions
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:text2sql-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/bigquery.user"

# Grant Vertex AI permissions
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:text2sql-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/aiplatform.user"

# Grant Data Catalog permissions (optional)
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:text2sql-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/datacatalog.viewer"
```

### 5. Install Dependencies

```bash
# Orchestrator
cd services/orchestrator
pip install -r requirements.txt

# Executor
cd services/executor
pip install -r requirements.txt
```

### 6. Test Connection

**Test BigQuery:**
```bash
python -c "
from google.cloud import bigquery
client = bigquery.Client()
result = client.query('SELECT 1 as test').result()
print('BigQuery OK:', list(result)[0]['test'])
"
```

**Test Vertex AI:**
```bash
python -c "
import vertexai
from vertexai.generative_models import GenerativeModel
vertexai.init(project='YOUR_PROJECT_ID', location='us-central1')
model = GenerativeModel('gemini-1.5-pro')
response = model.generate_content('Hello')
print('Vertex AI OK:', response.text[:50])
"
```

### 7. Run Services

**Terminal 1 - Orchestrator:**
```bash
cd services/orchestrator
python src/main.py
```

**Terminal 2 - Executor:**
```bash
cd services/executor
python src/main.py
```

**Terminal 3 - Frontend:**
```bash
npm run dev
```

---

## Production Deployment to Cloud Run

### Build and Deploy Orchestrator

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
    --set-env-vars="GCP_PROJECT_ID=YOUR_PROJECT_ID,USE_MOCK_CONTEXT=false,USE_MOCK_LLM=false,BIGQUERY_DATASET=your_dataset" \
    --set-secrets="GOOGLE_APPLICATION_CREDENTIALS=service-account-key:latest"
```

### Build and Deploy Executor

```bash
cd services/executor

# Build container
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/text2sql-executor

# Deploy to Cloud Run
gcloud run deploy text2sql-executor \
    --image gcr.io/YOUR_PROJECT_ID/text2sql-executor \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars="GCP_PROJECT_ID=YOUR_PROJECT_ID,USE_MOCK_DATA=false,BIGQUERY_DATASET=your_dataset"
```

---

## Configuration Reference

### Environment Variables

| Variable | Service | Default | Description |
|----------|---------|---------|-------------|
| `GCP_PROJECT_ID` | Both | - | Your GCP project ID |
| `BIGQUERY_PROJECT_ID` | Both | GCP_PROJECT_ID | BigQuery project ID |
| `BIGQUERY_DATASET` | Both | - | Default BigQuery dataset |
| `USE_MOCK_DATA` | Executor | true | Use mock BigQuery data |
| `USE_MOCK_CONTEXT` | Orchestrator | true | Use mock schema context |
| `USE_MOCK_LLM` | Orchestrator | true | Use mock LLM responses |
| `VERTEX_AI_PROJECT_ID` | Orchestrator | GCP_PROJECT_ID | Vertex AI project |
| `VERTEX_AI_LOCATION` | Orchestrator | us-central1 | Vertex AI region |
| `MODEL_NAME` | Orchestrator | gemini-1.5-pro | LLM model to use |
| `ENABLE_DATA_CATALOG` | Orchestrator | false | Enable Data Catalog |
| `ALLOWED_TABLES` | Both | all | Comma-separated allowed tables |
| `MAX_ROWS_RETURNED` | Both | 1000 | Max query result rows |
| `QUERY_TIMEOUT_SECONDS` | Both | 30 | Query timeout |

### Available Models

| Model | Use Case | Speed | Cost |
|-------|----------|-------|------|
| `gemini-1.5-pro` | Complex queries, high accuracy | Medium | Medium |
| `gemini-1.5-flash` | Simple queries, fast response | Fast | Low |
| `gemini-1.0-pro` | Legacy compatibility | Medium | Low |

---

## Monitoring & Observability

### View Logs

```bash
# Cloud Run logs
gcloud run services logs read text2sql-orchestrator --region us-central1
gcloud run services logs read text2sql-executor --region us-central1

# Filter by request
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=text2sql-orchestrator" --limit=50
```

### Key Metrics

Monitor these in Cloud Monitoring:

- `run.googleapis.com/request/latencies` - API response times
- `run.googleapis.com/request/count` - Request volume
- `bigquery.googleapis.com/jobs/bytes_processed` - Query costs
- `aiplatform.googleapis.com/predictions/count` - LLM usage

### Set Up Alerts

```bash
# Example: Alert on high error rate
gcloud alpha monitoring policies create --policy-from-file=error-rate-alert.yaml
```

---

## Security Best Practices

### 1. Use Secret Manager for Sensitive Data

```bash
# Store service account key
gcloud secrets create service-account-key --data-file=key.json
gcloud secrets versions access latest --secret=service-account-key
```

### 2. Restrict Table Access

```bash
# In .env
ALLOWED_TABLES=expenses,departments,budgets
EXCLUDED_TABLES=employees,sensitive_data
```

### 3. Enable Query Validation

All queries are validated before execution:
- Only SELECT statements allowed
- Cost estimation before execution
- Row limits enforced

### 4. Set Up VPC Service Controls (Enterprise)

```bash
# Create service perimeter
gcloud access-context-manager perimeters create ...
```

---

## Troubleshooting

### Common Issues

**"Permission denied"**
```bash
# Check service account permissions
gcloud projects get-iam-policy YOUR_PROJECT_ID \
    --flatten="bindings[].members" \
    --format="table(bindings.role)" \
    --filter="bindings.members:serviceAccount:text2sql-sa@..."
```

**"Dataset not found"**
- Verify BIGQUERY_DATASET environment variable
- Check dataset exists: `bq show YOUR_PROJECT_ID:YOUR_DATASET`

**"Quota exceeded"**
- Check quotas: `gcloud services quotas list --service=bigquery.googleapis.com`
- Request increase: https://console.cloud.google.com/iam-admin/quotas

**"Model not found"**
- Enable Vertex AI API: `gcloud services enable aiplatform.googleapis.com`
- Check region availability

### Debug Mode

Enable verbose logging:
```bash
export LOG_LEVEL=DEBUG
export ENABLE_TRACING=true
```

---

## Cost Optimization

### 1. Use Query Caching

BigQuery automatically caches results for 24 hours.

### 2. Set Byte Limits

```bash
# In executor
export MAX_BYTES_BILLED=10737418240  # 10 GB
```

### 3. Choose Right Model

- Use `gemini-1.5-flash` for simple queries
- Use `gemini-1.5-pro` for complex analysis

### 4. Monitor Costs

```bash
# Daily BigQuery costs
bq query --use_legacy_sql=false "
SELECT 
  DATE(creation_time) as date,
  SUM(total_bytes_processed) / POW(1024, 4) as tb_processed,
  SUM(total_bytes_processed) / POW(1024, 4) * 5 as estimated_cost_usd
FROM \`region-us.INFORMATION_SCHEMA.JOBS_BY_PROJECT\`
WHERE creation_time > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY 1
ORDER BY 1
"
```

---

## Next Steps

1. ✅ Test with mock data
2. ✅ Connect to real BigQuery
3. ✅ Enable Vertex AI
4. ⬜ Deploy to Cloud Run
5. ⬜ Set up monitoring
6. ⬜ Configure CI/CD
7. ⬜ Enable Data Catalog
8. ⬜ Set up VPC Service Controls (enterprise)

For detailed architecture, see `docs/architecture/`
For API specification, see `docs/api/openapi.yaml`
