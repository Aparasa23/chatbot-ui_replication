"""
Risk Scoring
Calculates risk score for SQL queries
"""

from typing import Dict, Any, Optional


class RiskScorer:
    """Calculate risk score for SQL queries"""
    
    def __init__(self):
        self.weights = {
            "complexity": 0.3,
            "data_sensitivity": 0.3,
            "cost": 0.2,
            "operation_type": 0.2
        }
    
    def calculate(self, sql: str, parse_result: Dict[str, Any], 
                 policy_result: Dict[str, Any]) -> float:
        """Calculate overall risk score (0-1)"""
        
        # If policy check failed, maximum risk
        if not policy_result["allowed"]:
            return 1.0
        
        # Complexity risk
        complexity_risk = parse_result.get("complexity_score", 0.0)
        
        # Data sensitivity risk (based on tables)
        sensitivity_risk = self._calculate_sensitivity_risk(
            parse_result.get("tables", [])
        )
        
        # Cost risk (estimated from complexity)
        cost_risk = self._estimate_cost_risk(parse_result)
        
        # Operation risk
        operation_risk = self._calculate_operation_risk(
            parse_result.get("statement_type", "")
        )
        
        # Weighted sum
        total_risk = (
            complexity_risk * self.weights["complexity"] +
            sensitivity_risk * self.weights["data_sensitivity"] +
            cost_risk * self.weights["cost"] +
            operation_risk * self.weights["operation_type"]
        )
        
        return min(1.0, max(0.0, total_risk))
    
    def _calculate_sensitivity_risk(self, tables: list) -> float:
        """Calculate risk based on table sensitivity"""
        
        SENSITIVE_TABLES = [
            "employees", "pii", "personal", "salary", 
            "compensation", "ssn", "credentials"
        ]
        
        risk = 0.0
        
        for table in tables:
            table_lower = table.lower()
            
            if any(sensitive in table_lower for sensitive in SENSITIVE_TABLES):
                risk += 0.5
        
        return min(1.0, risk)
    
    def _estimate_cost_risk(self, parse_result: Dict[str, Any]) -> float:
        """Estimate cost risk from query characteristics"""
        
        risk = 0.0
        
        # More joins = potentially more data scanned
        join_count = parse_result.get("join_count", 0)
        if join_count > 3:
            risk += 0.3
        elif join_count > 1:
            risk += 0.15
        
        # No WHERE clause might scan entire table
        # (simplified - in production, check actual predicates)
        
        # Subqueries can be expensive
        if parse_result.get("has_subquery", False):
            risk += 0.2
        
        # Aggregations over large datasets
        if parse_result.get("has_aggregation", False):
            risk += 0.1
        
        return min(1.0, risk)
    
    def _calculate_operation_risk(self, statement_type: str) -> float:
        """Calculate risk based on operation type"""
        
        OPERATION_RISK = {
            "SELECT": 0.0,
            "CREATE": 0.5,
            "ALTER": 0.6,
            "DROP": 1.0,
            "DELETE": 0.9,
            "INSERT": 0.7,
            "UPDATE": 0.8
        }
        
        return OPERATION_RISK.get(statement_type, 0.5)
    
    def estimate_cost(self, sql: str) -> str:
        """Estimate query cost in USD"""
        
        # Simplified cost estimation
        # BigQuery: $5 per TB scanned
        
        sql_upper = sql.upper()
        
        # Base estimate
        base_cost = 0.001  # $0.001 minimum
        
        # Add for complexity
        if "JOIN" in sql_upper:
            base_cost *= (2 + sql_upper.count("JOIN"))
        
        if "GROUP BY" in sql_upper:
            base_cost *= 1.5
        
        if "ORDER BY" in sql_upper:
            base_cost *= 1.2
        
        if "DISTINCT" in sql_upper:
            base_cost *= 1.3
        
        # Format cost
        if base_cost < 0.01:
            return f"${base_cost:.3f}"
        elif base_cost < 1.0:
            return f"${base_cost:.2f}"
        else:
            return f"${base_cost:.2f}"
    
    def get_risk_level(self, risk_score: float) -> str:
        """Convert risk score to risk level"""
        
        if risk_score >= 0.7:
            return "high"
        elif risk_score >= 0.4:
            return "medium"
        else:
            return "low"
    
    def get_recommendations(self, risk_score: float, 
                          parse_result: Dict[str, Any]) -> list:
        """Get recommendations to reduce risk"""
        
        recommendations = []
        
        if risk_score > 0.7:
            recommendations.append("Consider breaking this query into smaller parts")
        
        if parse_result.get("join_count", 0) > 3:
            recommendations.append("Reduce number of joins or use CTEs")
        
        if parse_result.get("has_subquery", False):
            recommendations.append("Consider converting subquery to JOIN")
        
        if not recommendations:
            recommendations.append("Query looks good!")
        
        return recommendations
