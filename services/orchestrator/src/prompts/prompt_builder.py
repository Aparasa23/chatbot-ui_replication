"""
Prompt Builder
Constructs prompts for LLM with proper context
"""

from typing import Dict, List, Any, Optional


class PromptBuilder:
    """Builds prompts for SQL generation with context enrichment"""
    
    def __init__(self):
        self.system_prompt = """You are an expert SQL generator for expense forecasting and financial analysis.
Your task is to convert natural language queries into accurate, efficient BigQuery SQL queries.

Guidelines:
1. Only generate SELECT statements (no modifications)
2. Use proper JOIN syntax based on provided relationships
3. Include appropriate WHERE clauses for filters
4. Use DATE functions for time-based queries
5. Add comments for complex logic
6. Optimize for BigQuery performance
7. Always include LIMIT for ranking queries unless aggregation
"""
    
    def build_prompt(self, query: str, schema_context: Dict[str, Any], 
                    conversation_history: Optional[List[Dict]] = None) -> str:
        """Build complete prompt with context"""
        
        prompt = f"{self.system_prompt}\n\n"
        
        # Add schema context
        prompt += "Database Schema:\n"
        prompt += self._format_schema(schema_context)
        prompt += "\n"
        
        # Add business glossary if available
        if "business_terms" in schema_context and schema_context["business_terms"]:
            prompt += "\nBusiness Terms:\n"
            for term_key, term_data in schema_context["business_terms"].items():
                prompt += f"- {term_data['term']}: {term_data['definition']}\n"
                if term_data.get('calculation'):
                    prompt += f"  Calculation: {term_data['calculation']}\n"
            prompt += "\n"
        
        # Add conversation history if available
        if conversation_history:
            prompt += "\nConversation History:\n"
            for msg in conversation_history[-3:]:  # Last 3 messages
                role = "User" if msg["role"] == "user" else "Assistant"
                prompt += f"{role}: {msg['content']}\n"
            prompt += "\n"
        
        # Add the actual query
        prompt += f"\nUser Query: {query}\n"
        prompt += "\nGenerate the SQL query:"
        
        return prompt
    
    def _format_schema(self, schema_context: Dict[str, Any]) -> str:
        """Format schema for prompt"""
        formatted = ""
        
        tables = schema_context.get("tables", {})
        relations = schema_context.get("relations", [])
        
        for table_name, table_data in tables.items():
            formatted += f"\nTable: {table_name}\n"
            formatted += f"  Description: {table_data.get('description', '')}\n"
            formatted += "  Columns:\n"
            
            for col in table_data.get("columns", []):
                formatted += f"    - {col['name']} ({col['type']})"
                if col.get('description'):
                    formatted += f": {col['description']}"
                formatted += "\n"
        
        if relations:
            formatted += "\nRelationships:\n"
            for rel in relations:
                formatted += f"  {rel['from_table']}.{rel['from_column']} -> "
                formatted += f"{rel['to_table']}.{rel['to_column']}\n"
        
        return formatted
    
    def build_validation_prompt(self, sql: str, schema_context: Dict[str, Any]) -> str:
        """Build prompt for SQL validation"""
        
        prompt = """You are a SQL validation expert. Review the following SQL query for:
1. Syntax correctness
2. Security (only SELECT allowed)
3. Performance considerations
4. Proper use of provided schema

"""
        prompt += f"Schema:\n{self._format_schema(schema_context)}\n\n"
        prompt += f"SQL Query to Validate:\n{sql}\n\n"
        prompt += "Provide validation result and any issues found."
        
        return prompt
    
    def build_explanation_prompt(self, sql: str, query: str) -> str:
        """Build prompt for generating natural language explanation"""
        
        return f"""Explain the following SQL query in simple business terms.
Original Question: {query}

SQL Query:
{sql}

Provide:
1. What data is being retrieved
2. Key operations (aggregations, filters, joins)
3. Business insights this query provides

Keep the explanation concise and business-friendly."""
