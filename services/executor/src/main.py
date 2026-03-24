"""
SQL Guardrails and Executor Service
Validates, executes SQL queries and returns results
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
import os

from guardrails.sql_parser import SQLParser
from guardrails.policies import PolicyChecker
from guardrails.risk_scoring import RiskScorer
from execution.bigquery_client import BigQueryExecutor

app = FastAPI(
    title="SQL Guardrails and Executor",
    description="Validates and executes SQL queries with guardrails",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
sql_parser = SQLParser()
policy_checker = PolicyChecker()
risk_scorer = RiskScorer()
bq_executor = BigQueryExecutor()


class ValidateRequest(BaseModel):
    sql: str
    context: Optional[Dict[str, Any]] = None


class ValidateResponse(BaseModel):
    is_valid: bool
    risk_level: str
    risk_score: float
    issues: List[str]
    cost_estimate: str
    recommendations: List[str]


class ExecuteRequest(BaseModel):
    sql: str
    limit: Optional[int] = 1000


class ExecuteResponse(BaseModel):
    success: bool
    data: List[Dict[str, Any]]
    row_count: int
    execution_time_ms: float
    bytes_processed: int
    cost_estimate: str


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "sql-guardrails-executor",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.post("/api/validate", response_model=ValidateResponse)
async def validate_sql(request: ValidateRequest):
    """Validate SQL query with guardrails"""
    
    # Parse SQL
    parse_result = sql_parser.parse(request.sql)
    if not parse_result["success"]:
        return ValidateResponse(
            is_valid=False,
            risk_level="high",
            risk_score=1.0,
            issues=parse_result["errors"],
            cost_estimate="N/A",
            recommendations=["Fix SQL syntax errors"]
        )
    
    # Check policies
    policy_result = policy_checker.check(request.sql)
    
    # Calculate risk score
    risk_score = risk_scorer.calculate(
        sql=request.sql,
        parse_result=parse_result,
        policy_result=policy_result
    )
    
    # Determine risk level
    if risk_score >= 0.7:
        risk_level = "high"
    elif risk_score >= 0.4:
        risk_level = "medium"
    else:
        risk_level = "low"
    
    # Estimate cost
    cost_estimate = risk_scorer.estimate_cost(request.sql)
    
    # Generate recommendations
    recommendations = []
    if risk_score > 0.5:
        recommendations.append("Consider adding LIMIT clause")
    if parse_result["has_join"] and parse_result["join_count"] > 3:
        recommendations.append("Query has many joins - verify performance")
    
    is_valid = policy_result["allowed"] and risk_score < 0.8
    
    return ValidateResponse(
        is_valid=is_valid,
        risk_level=risk_level,
        risk_score=round(risk_score, 2),
        issues=policy_result["issues"],
        cost_estimate=cost_estimate,
        recommendations=recommendations
    )


@app.post("/api/execute", response_model=ExecuteResponse)
async def execute_sql(request: ExecuteRequest):
    """Execute SQL query and return results"""
    
    # First validate
    validation = await validate_sql(ValidateRequest(sql=request.sql))
    
    if not validation.is_valid:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Query failed validation",
                "issues": validation.issues,
                "risk_level": validation.risk_level
            }
        )
    
    # Execute query
    try:
        result = bq_executor.execute(
            sql=request.sql,
            limit=request.limit
        )
        
        return ExecuteResponse(
            success=True,
            data=result["data"],
            row_count=result["row_count"],
            execution_time_ms=result["execution_time_ms"],
            bytes_processed=result["bytes_processed"],
            cost_estimate=result["cost_estimate"]
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Execution error: {str(e)}"
        )


@app.post("/api/dryrun")
async def dryrun_sql(request: ValidateRequest):
    """Dry run SQL to get cost estimate without executing"""
    
    result = bq_executor.dry_run(request.sql)
    
    return {
        "success": True,
        "bytes_processed": result["bytes_processed"],
        "cost_estimate": result["cost_estimate"],
        "would_succeed": result["valid"]
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8001))
    uvicorn.run(app, host="0.0.0.0", port=port)
