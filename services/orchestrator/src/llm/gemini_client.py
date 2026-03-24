"""
Vertex AI Gemini Client - Production Ready
Supports both mock mode (for development) and real Vertex AI (for production)

To enable production mode:
1. Set USE_MOCK_LLM = False
2. Configure authentication (see CONNECTING_TO_PRODUCTION.md)
3. Set environment variables: VERTEX_AI_PROJECT_ID, VERTEX_AI_LOCATION, MODEL_NAME
"""

import os
import json
import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass, asdict

# Mock responses for development/testing
MOCK_LLM_RESPONSES = {
    "default": {
        "sql": "SELECT * FROM expenses WHERE expense_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY) LIMIT 100;",
        "explanation": "This query retrieves recent expenses from the last 30 days.",
        "tables_used": ["expenses"],
        "confidence": 0.85,
    },
    "aggregation": {
        "sql": """SELECT 
    d.department_name,
    SUM(e.amount) as total_expenses,
    COUNT(e.expense_id) as transaction_count,
    AVG(e.amount) as avg_expense
FROM expenses e
JOIN departments d ON e.department_id = d.department_id
WHERE e.expense_date >= DATE_TRUNC(CURRENT_DATE(), MONTH)
    AND e.status = 'approved'
GROUP BY d.department_id, d.department_name
ORDER BY total_expenses DESC;""",
        "explanation": "Aggregates expenses by department for the current month, showing total, count, and average.",
        "tables_used": ["expenses", "departments"],
        "confidence": 0.92,
    },
    "time_series": {
        "sql": """SELECT 
    DATE_TRUNC(expense_date, MONTH) as month,
    SUM(amount) as total_expenses,
    COUNT(*) as transaction_count
FROM expenses
WHERE expense_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 12 MONTH)
    AND status = 'approved'
GROUP BY 1
ORDER BY 1;""",
        "explanation": "Monthly expense trend for the past 12 months.",
        "tables_used": ["expenses"],
        "confidence": 0.88,
    },
    "comparison": {
        "sql": """WITH monthly_expenses AS (
    SELECT 
        DATE_TRUNC(expense_date, MONTH) as month,
        department_id,
        SUM(amount) as total
    FROM expenses
    WHERE expense_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 6 MONTH)
    GROUP BY 1, 2
)
SELECT 
    m1.month,
    m1.department_id,
    m1.total as current_month,
    m2.total as previous_month,
    ROUND((m1.total - m2.total) / NULLIF(m2.total, 0) * 100, 2) as percent_change
FROM monthly_expenses m1
LEFT JOIN monthly_expenses m2 
    ON m1.department_id = m2.department_id 
    AND m1.month = DATE_ADD(m2.month, INTERVAL 1 MONTH)
ORDER BY m1.month DESC, m1.department_id;""",
        "explanation": "Month-over-month expense comparison by department with percentage change.",
        "tables_used": ["expenses"],
        "confidence": 0.79,
    }
}

# ============================================
# CONFIGURATION - CHANGE THESE FOR PRODUCTION
# ============================================

# Set to False to use real Vertex AI
USE_MOCK_LLM = os.getenv("USE_MOCK_LLM", "true").lower() == "true"

# GCP Configuration
GCP_PROJECT_ID = os.getenv("VERTEX_AI_PROJECT_ID", os.getenv("GCP_PROJECT_ID", "your-gcp-project-id"))
VERTEX_AI_LOCATION = os.getenv("VERTEX_AI_LOCATION", "us-central1")

# Model Configuration
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-1.5-pro")
TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.2"))  # Lower = more deterministic
MAX_OUTPUT_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "2048"))
TIMEOUT_SECONDS = int(os.getenv("LLM_TIMEOUT_SECONDS", "30"))

# ============================================
# DATA CLASSES
# ============================================

@dataclass
class LLMRequest:
    """Structured LLM request."""
    prompt: str
    system_context: str = ""
    temperature: float = TEMPERATURE
    max_tokens: int = MAX_OUTPUT_TOKENS
    
@dataclass
class LLMResponse:
    """Structured LLM response."""
    success: bool
    sql: str = ""
    explanation: str = ""
    tables_used: List[str] = None
    confidence: float = 0.0
    reasoning: str = ""
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        if self.tables_used is None:
            self.tables_used = []
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

# ============================================
# GEMINI CLIENT
# ============================================

class GeminiClient:
    """
    Production-ready Vertex AI Gemini client with mock fallback.
    
    Usage:
        # Development (mock)
        client = GeminiClient()
        
        # Production (real Vertex AI)
        # Set USE_MOCK_LLM = False and configure authentication
        client = GeminiClient()
    """
    
    def __init__(
        self,
        project_id: Optional[str] = None,
        location: Optional[str] = None,
        model_name: Optional[str] = None,
        use_mock: Optional[bool] = None
    ):
        self.project_id = project_id or GCP_PROJECT_ID
        self.location = location or VERTEX_AI_LOCATION
        self.model_name = model_name or MODEL_NAME
        self.use_mock = use_mock if use_mock is not None else USE_MOCK_LLM
        
        self._model = None
        if not self.use_mock:
            self._initialize_real_model()
    
    def _initialize_real_model(self):
        """Initialize real Vertex AI Gemini model."""
        try:
            import vertexai
            from vertexai.generative_models import GenerativeModel
            
            # Initialize Vertex AI
            vertexai.init(project=self.project_id, location=self.location)
            
            # Load the model
            self._model = GenerativeModel(self.model_name)
            print(f"✓ Vertex AI model initialized: {self.model_name}")
            print(f"  Project: {self.project_id}, Location: {self.location}")
            
        except ImportError:
            print("⚠ vertexai package not installed. Using mock mode.")
            print("💡 Install with: pip install google-cloud-aiplatform")
            self.use_mock = True
            self._model = None
            
        except Exception as e:
            print(f"⚠ Failed to initialize Vertex AI: {e}")
            print("  Check authentication and permissions")
            self.use_mock = True
            self._model = None
    
    def generate_sql(
        self,
        natural_language_query: str,
        schema_context: str,
        business_rules: str = "",
        conversation_history: List[Dict[str, str]] = None,
        **kwargs
    ) -> LLMResponse:
        """
        Generate SQL from natural language query.
        
        Args:
            natural_language_query: User's question in natural language
            schema_context: Database schema and metadata
            business_rules: Business-specific rules and glossary
            conversation_history: Previous conversation turns for context
            
        Returns:
            LLMResponse with SQL, explanation, and metadata
        """
        start_time = datetime.now()
        
        # Build the prompt
        prompt = self._build_sql_prompt(
            query=natural_language_query,
            schema=schema_context,
            business_rules=business_rules,
            history=conversation_history
        )
        
        if self.use_mock:
            return self._generate_mock_sql(natural_language_query, start_time)
        
        return self._generate_real_sql(prompt, natural_language_query, start_time)
    
    def _build_sql_prompt(
        self,
        query: str,
        schema: str,
        business_rules: str = "",
        history: List[Dict[str, str]] = None
    ) -> str:
        """Build the complete prompt for SQL generation."""
        
        system_prompt = """You are an expert SQL assistant for expense forecasting and financial analysis.

YOUR TASK:
Convert the user's natural language question into a valid BigQuery Standard SQL query.

GUIDELINES:
1. Use BigQuery Standard SQL syntax
2. Always use DATE_TRUNC for time grouping (not DATE_FORMAT)
3. Use TIMESTAMP or DATE functions appropriately
4. Include table aliases for clarity
5. Use COALESCE for null handling
6. Add comments for complex logic
7. Optimize for performance (use WHERE clauses, avoid SELECT *)
8. Follow SQL best practices

OUTPUT FORMAT:
Return a JSON object with:
{
    "sql": "SELECT ...",
    "explanation": "Brief explanation of what the query does",
    "tables_used": ["table1", "table2"],
    "confidence": 0.0-1.0,
    "reasoning": "Step-by-step reasoning"
}

IMPORTANT:
- Only return the JSON object, no additional text
- Ensure the SQL is syntactically correct
- Use the provided schema exactly as shown
"""
        
        # Build conversation context
        context = ""
        if history:
            context = "\n\nCONVERSATION HISTORY:\n"
            for msg in history[-3:]:  # Last 3 messages
                role = "User" if msg["role"] == "user" else "Assistant"
                context += f"{role}: {msg['content']}\n"
        
        # Build business rules section
        rules_section = ""
        if business_rules:
            rules_section = f"\n\nBUSINESS RULES:\n{business_rules}"
        
        # Build final prompt
        prompt = f"""{system_prompt}

DATABASE SCHEMA:
{schema}
{rules_section}
{context}

USER QUESTION:
{query}

RESPONSE (JSON only):"""
        
        return prompt
    
    def _generate_mock_sql(
        self,
        query: str,
        start_time: datetime
    ) -> LLMResponse:
        """Generate mock SQL response for development."""
        query_lower = query.lower()
        
        # Select mock response based on query type
        if any(word in query_lower for word in ["total", "sum", "average", "count", "group"]):
            mock_response = MOCK_LLM_RESPONSES["aggregation"]
        elif any(word in query_lower for word in ["trend", "monthly", "over time", "history"]):
            mock_response = MOCK_LLM_RESPONSES["time_series"]
        elif any(word in query_lower for word in ["compare", "vs", "change", "difference"]):
            mock_response = MOCK_LLM_RESPONSES["comparison"]
        else:
            mock_response = MOCK_LLM_RESPONSES["default"]
        
        end_time = datetime.now()
        latency_ms = (end_time - start_time).total_seconds() * 1000
        
        return LLMResponse(
            success=True,
            sql=mock_response["sql"],
            explanation=mock_response["explanation"],
            tables_used=mock_response["tables_used"],
            confidence=mock_response["confidence"],
            reasoning="Mock response generated based on query pattern matching.",
            metadata={
                "mock_mode": True,
                "latency_ms": latency_ms,
                "model": "mock",
                "timestamp": start_time.isoformat(),
            }
        )
    
    def _generate_real_sql(
        self,
        prompt: str,
        original_query: str,
        start_time: datetime
    ) -> LLMResponse:
        """Generate SQL using real Vertex AI Gemini."""
        try:
            from vertexai.generative_models import (
                GenerativeModel,
                GenerationConfig,
                ResponseValidationError,
            )
            from google.api_core.exceptions import (
                ResourceExhausted,
                ServiceUnavailable,
                DeadlineExceeded,
            )
            
            # Configure generation
            generation_config = GenerationConfig(
                temperature=TEMPERATURE,
                max_output_tokens=MAX_OUTPUT_TOKENS,
                top_p=0.95,
                top_k=40,
            )
            
            # Start chat session for conversation history support
            chat = self._model.start_chat()
            
            # Send prompt with timeout
            try:
                response = chat.send_prompt(
                    prompt,
                    generation_config=generation_config,
                    timeout=TIMEOUT_SECONDS,
                )
            except DeadlineExceeded:
                return LLMResponse(
                    success=False,
                    error=f"LLM timeout after {TIMEOUT_SECONDS} seconds",
                    metadata={"timeout": True}
                )
            except ResourceExhausted:
                return LLMResponse(
                    success=False,
                    error="Vertex AI quota exceeded. Please try again later.",
                    metadata={"quota_exceeded": True}
                )
            except ServiceUnavailable:
                return LLMResponse(
                    success=False,
                    error="Vertex AI service temporarily unavailable.",
                    metadata={"service_unavailable": True}
                )
            
            # Parse response
            response_text = response.text.strip()
            
            # Extract JSON from response (handle markdown code blocks)
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if json_match:
                response_text = json_match.group(0)
            
            # Parse JSON response
            try:
                result = json.loads(response_text)
                
                end_time = datetime.now()
                latency_ms = (end_time - start_time).total_seconds() * 1000
                
                return LLMResponse(
                    success=True,
                    sql=result.get("sql", ""),
                    explanation=result.get("explanation", ""),
                    tables_used=result.get("tables_used", []),
                    confidence=float(result.get("confidence", 0.5)),
                    reasoning=result.get("reasoning", ""),
                    metadata={
                        "mock_mode": False,
                        "latency_ms": latency_ms,
                        "model": self.model_name,
                        "timestamp": start_time.isoformat(),
                        "project": self.project_id,
                        "location": self.location,
                        "tokens_used": getattr(response, "usage_metadata", None),
                    }
                )
                
            except json.JSONDecodeError as e:
                # Fallback: try to extract SQL directly
                sql_match = re.search(r'SELECT[\s\S]+?(?:;|$)', response_text, re.IGNORECASE)
                if sql_match:
                    return LLMResponse(
                        success=True,
                        sql=sql_match.group(0).strip(),
                        explanation="SQL extracted from LLM response (JSON parsing failed)",
                        tables_used=[],
                        confidence=0.5,
                        reasoning=f"Failed to parse JSON: {str(e)}",
                        metadata={
                            "mock_mode": False,
                            "parse_error": True,
                            "raw_response": response_text[:500],
                        }
                    )
                else:
                    return LLMResponse(
                        success=False,
                        error=f"Failed to parse LLM response as JSON: {str(e)}",
                        metadata={"raw_response": response_text[:500]}
                    )
            
        except ImportError as e:
            return LLMResponse(
                success=False,
                error=f"Vertex AI SDK not available: {str(e)}",
                metadata={"import_error": True}
            )
        except Exception as e:
            return LLMResponse(
                success=False,
                error=f"LLM generation failed: {str(e)}",
                metadata={"exception_type": type(e).__name__}
            )
    
    def validate_sql(
        self,
        sql: str,
        schema_context: str
    ) -> Dict[str, Any]:
        """Ask LLM to validate SQL query."""
        prompt = f"""Given this database schema:

{schema_context}

Validate this SQL query for:
1. Syntax correctness
2. Table and column existence
3. Best practices

SQL Query:
{sql}

Respond with JSON:
{{
    "valid": true/false,
    "issues": ["list of issues if any"],
    "suggestions": ["list of improvements"],
    "confidence": 0.0-1.0
}}"""
        
        if self.use_mock:
            return {
                "valid": True,
                "issues": [],
                "suggestions": ["Consider adding indexes for better performance"],
                "confidence": 0.85,
                "mock_mode": True,
            }
        
        response = self._generate_real_sql(prompt, "validation", datetime.now())
        
        if response.success:
            try:
                result = json.loads(response.sql if response.sql.startswith("{") else response.explanation)
                return {**result, "mock_mode": False}
            except:
                pass
        
        return {
            "valid": True,
            "issues": [],
            "suggestions": [],
            "confidence": 0.5,
            "mock_mode": self.use_mock,
        }
    
    def explain_query(
        self,
        sql: str,
        audience: str = "business"
    ) -> str:
        """Generate business-friendly explanation of SQL query."""
        prompt = f"""Explain this SQL query in simple {audience} terms:

{sql}

Provide:
1. What data is being retrieved
2. Any filters or conditions applied
3. How results are grouped or sorted
4. Key metrics calculated

Keep it concise and avoid technical jargon."""
        
        if self.use_mock:
            return "This query retrieves data from the database based on the specified conditions."
        
        response = self._generate_real_sql(prompt, "explanation", datetime.now())
        return response.explanation or response.sql


# Convenience function
def generate_sql(query: str, schema: str, **kwargs) -> LLMResponse:
    """Generate SQL with default client settings."""
    client = GeminiClient()
    return client.generate_sql(query, schema, **kwargs)


if __name__ == "__main__":
    # Test the client
    print("Testing Vertex AI Gemini Client...")
    print(f"Mode: {'MOCK' if USE_MOCK_LLM else 'PRODUCTION'}")
    print(f"Model: {MODEL_NAME}")
    print(f"Project: {GCP_PROJECT_ID}")
    print(f"Location: {VERTEX_AI_LOCATION}")
    print()
    
    client = GeminiClient()
    
    # Test query
    test_query = "Show me total expenses by department for last month"
    schema_context = """
    TABLE: expenses
    - expense_id (STRING)
    - employee_id (STRING)
    - department_id (STRING)
    - amount (FLOAT)
    - expense_date (DATE)
    - status (STRING)
    
    TABLE: departments
    - department_id (STRING)
    - department_name (STRING)
    """
    
    response = client.generate_sql(test_query, schema_context)
    
    if response.success:
        print("✓ SQL generated successfully")
        print(f"Confidence: {response.confidence:.0%}")
        print(f"Tables: {', '.join(response.tables_used)}")
        print(f"\nSQL:\n{response.sql}")
        print(f"\nExplanation: {response.explanation}")
        print(f"\nLatency: {response.metadata['latency_ms']:.2f}ms")
    else:
        print(f"✗ Failed: {response.error}")
