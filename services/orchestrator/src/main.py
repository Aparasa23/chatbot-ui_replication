"""
Text-to-SQL Orchestrator Service
Cloud Run entry point that handles the complete text2sql pipeline
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import json
import os
from datetime import datetime

# Import pipeline components
from pipelines.text2sql_pipeline import Text2SQLPipeline
from context.schema_context import SchemaContext
from prompts.prompt_builder import PromptBuilder

app = FastAPI(
    title="Text2SQL Orchestrator",
    description="Text-to-SQL Expense Forecasting System - Orchestrator Service",
    version="1.0.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
schema_context = SchemaContext()
prompt_builder = PromptBuilder()
pipeline = Text2SQLPipeline(schema_context, prompt_builder)


class ChatRequest(BaseModel):
    query: str
    conversation_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    sql: str
    explanation: str
    confidence_score: float
    tables_involved: List[str]
    validation_status: str
    risk_level: str
    cost_estimate: str
    follow_up_questions: List[str]
    timestamp: str


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "text2sql-orchestrator",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/api/schema")
async def get_schema():
    """Get database schema context"""
    return {
        "tables": schema_context.get_all_tables(),
        "relations": schema_context.get_relations(),
        "business_glossary": schema_context.get_business_glossary()
    }


@app.get("/api/suggestions")
async def get_suggestions():
    """Get suggested queries"""
    return {
        "suggestions": [
            "Show total expenses by department for last quarter",
            "Find top 10 vendors by total spend",
            "Compare budget vs actual expenses by month",
            "List employees with expenses over $5000",
            "Show expense trends by category for 2024"
        ]
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint that processes natural language queries
    and returns SQL with context
    """
    try:
        # Run the complete pipeline
        result = pipeline.process_query(
            query=request.query,
            conversation_id=request.conversation_id
        )
        
        return ChatResponse(
            sql=result["sql"],
            explanation=result["explanation"],
            confidence_score=result["confidence_score"],
            tables_involved=result["tables_involved"],
            validation_status=result["validation_status"],
            risk_level=result["risk_level"],
            cost_estimate=result["cost_estimate"],
            follow_up_questions=result["follow_up_questions"],
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )


@app.get("/api/context/status")
async def get_context_status():
    """Get context building status"""
    return {
        "schema_loaded": True,
        "tables_count": len(schema_context.get_all_tables()),
        "relations_count": len(schema_context.get_relations()),
        "glossary_terms": len(schema_context.get_business_glossary()),
        "last_updated": datetime.utcnow().isoformat()
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
