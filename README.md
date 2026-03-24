<<<<<<< HEAD
# chatbot-ui_replication
=======
# Text-to-SQL Platform

A production-ready Text-to-SQL system for expense forecasting following GCP best practices.

## Architecture

Based on the high-level architecture with these components:

1. **User Interface** - React frontend with chat/search UI
2. **Request Understanding** - Intent detection, entity extraction, time recognition
3. **Context Enrichment** - Schema & metadata from BigQuery, business glossary, relation mapping
4. **SQL Generation** - LLM-powered with prompt builder
5. **Validation & Guardrails** - SQL validation, cost/risk checks, policy compliance
6. **Result Delivery** - Tables, charts, narrative insights, AI summary

## Project Structure

```
text2sql-platform/
├─ services/
│  ├─ orchestrator/          # Cloud Run: Main text2sql pipeline
│  │  ├─ src/
│  │  │  ├─ main.py          # HTTP entrypoint
│  │  │  ├─ pipelines/       # Pipeline flow
│  │  │  ├─ context/         # Schema & context building
│  │  │  └─ prompts/         # Prompt templates
│  │  └─ requirements.txt
│  │
│  └─ executor/              # Cloud Run: SQL validation & execution
│     ├─ src/
│     │  ├─ main.py
│     │  ├─ guardrails/      # SQL parsing, policies, risk scoring
│     │  └─ execution/       # BigQuery client
│     └─ requirements.txt
│
└─ src/                      # React frontend
   └─ App.tsx
```

## Quick Start

### Backend (Python)

**Orchestrator Service:**
```bash
cd services/orchestrator
pip install -r requirements.txt
python src/main.py
```

**Executor Service:**
```bash
cd services/executor
pip install -r requirements.txt
python src/main.py
```

### Frontend (React)

```bash
npm install
npm run dev
```

## Features

### Context Builder
- Extracts schemas from BigQuery (mocked for demo, ready for GCP)
- Builds relation mappings automatically
- Loads business glossary terms
- Provides column statistics and sample values

### SQL Generation Pipeline
1. **Request Understanding**: Detects intent, extracts entities/metrics, recognizes time ranges
2. **Context Enrichment**: Fetches relevant schema and business terms
3. **SQL Generation**: Rule-based generation (LLM integration ready)
4. **Validation**: Checks for dangerous operations, calculates risk score
5. **Result Delivery**: Returns SQL with confidence score, cost estimate, follow-up questions

### Guardrails
- Only SELECT statements allowed
- Policy compliance checks
- Risk scoring (low/medium/high)
- Cost estimation
- SQL injection prevention

## GCP Integration (Production)

To connect to real GCP services:

1. **BigQuery**: Set `GOOGLE_APPLICATION_CREDENTIALS`
2. **Data Catalog**: For business metadata
3. **Vertex AI**: For LLM-powered SQL generation
4. **Secret Manager**: For credentials
5. **Cloud Run**: Deploy services
6. **Cloud Endpoints**: API gateway

## API Endpoints

### Orchestrator (Port 8000)
- `GET /health` - Health check
- `GET /api/schema` - Get database schema
- `GET /api/suggestions` - Get suggested queries
- `POST /api/chat` - Process natural language query
- `GET /api/context/status` - Context loading status

### Executor (Port 8001)
- `GET /health` - Health check
- `POST /api/validate` - Validate SQL query
- `POST /api/execute` - Execute SQL query
- `POST /api/dryrun` - Dry run for cost estimate

## Mock Tables

The system includes 5 mock tables for expense forecasting:
- **expenses** (1.25M rows) - Employee expense transactions
- **employees** (15K rows) - Employee master data
- **departments** (150 rows) - Organizational structure
- **budgets** (2.4K rows) - Department budgets
- **vendors** (5K rows) - Vendor master data

## Example Queries

- "Show total expenses by department for last quarter"
- "Find top 10 vendors by total spend"
- "Compare budget vs actual expenses by month"
- "List employees with expenses over $5000"
- "Show expense trends by category for 2024"

## Technology Stack

**Backend:**
- FastAPI (Python)
- sqlglot (SQL parsing)
- google-cloud-bigquery
- google-cloud-datacatalog
- Vertex AI (for LLM)

**Frontend:**
- React + TypeScript
- Tailwind CSS
- Vite
- lucide-react (icons)

**Infrastructure:**
- Google Cloud Run
- Cloud Endpoints (ESPv2)
- BigQuery
- Data Catalog
- Secret Manager

## Security

- SQL injection prevention
- Role-based access control (ready)
- Policy enforcement
- Audit logging (ready)
- DLP integration (ready)

## Monitoring

- OpenTelemetry tracing
- Structured logging
- Query tracking
- User feedback collection
- Cost monitoring
>>>>>>> 7d26faf (Updated)
