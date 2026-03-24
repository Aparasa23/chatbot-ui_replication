"""
SQL Parser using sqlglot
Parses and validates SQL syntax
"""

from typing import Dict, Any, List, Optional
import sqlglot
from sqlglot import parse, exp


class SQLParser:
    """Parse and analyze SQL queries"""
    
    def __init__(self):
        self.dialect = "bigquery"
    
    def parse(self, sql: str) -> Dict[str, Any]:
        """Parse SQL and extract metadata"""
        
        try:
            parsed = parse(sql, read=self.dialect)
            
            if not parsed or len(parsed) == 0:
                return {
                    "success": False,
                    "errors": ["Failed to parse SQL"],
                    "statement_type": None,
                    "tables": [],
                    "columns": [],
                    "has_join": False,
                    "join_count": 0,
                    "has_subquery": False,
                    "has_aggregation": False,
                    "complexity_score": 0.0
                }
            
            statement = parsed[0]
            statement_type = statement.key.upper()
            
            # Extract tables
            tables = self._extract_tables(statement)
            
            # Extract columns
            columns = self._extract_columns(statement)
            
            # Check for joins
            joins = list(statement.find_all(exp.Join))
            has_join = len(joins) > 0
            join_count = len(joins)
            
            # Check for subqueries
            subqueries = list(statement.find_all(exp.Subquery))
            has_subquery = len(subqueries) > 0
            
            # Check for aggregations
            aggregations = list(statement.find_all(exp.AggFunc))
            has_aggregation = len(aggregations) > 0
            
            # Calculate complexity
            complexity = self._calculate_complexity(
                joins=join_count,
                subqueries=len(subqueries),
                aggregations=len(aggregations),
                has_where=statement.find(exp.Where) is not None,
                has_group_by=statement.find(exp.Group) is not None,
                has_having=statement.find(exp.Having) is not None
            )
            
            return {
                "success": True,
                "errors": [],
                "statement_type": statement_type,
                "tables": tables,
                "columns": columns,
                "has_join": has_join,
                "join_count": join_count,
                "has_subquery": has_subquery,
                "has_aggregation": has_aggregation,
                "complexity_score": complexity
            }
            
        except Exception as e:
            return {
                "success": False,
                "errors": [str(e)],
                "statement_type": None,
                "tables": [],
                "columns": [],
                "has_join": False,
                "join_count": 0,
                "has_subquery": False,
                "has_aggregation": False,
                "complexity_score": 0.0
            }
    
    def _extract_tables(self, statement) -> List[str]:
        """Extract table names from SQL"""
        tables = []
        
        for table in statement.find_all(exp.Table):
            table_name = table.name
            if table.db:
                table_name = f"{table.db}.{table_name}"
            tables.append(table_name)
        
        return list(set(tables))
    
    def _extract_columns(self, statement) -> List[str]:
        """Extract column names from SQL"""
        columns = []
        
        for col in statement.find_all(exp.Column):
            col_name = col.name
            if col.table:
                col_name = f"{col.table}.{col_name}"
            columns.append(col_name)
        
        return list(set(columns))
    
    def _calculate_complexity(self, joins: int, subqueries: int, 
                            aggregations: int, has_where: bool,
                            has_group_by: bool, has_having: bool) -> float:
        """Calculate SQL complexity score (0-1)"""
        
        score = 0.0
        
        # Joins contribute to complexity
        score += min(0.3, joins * 0.1)
        
        # Subqueries add complexity
        score += min(0.3, subqueries * 0.15)
        
        # Aggregations
        score += min(0.2, aggregations * 0.05)
        
        # Clauses
        if has_where:
            score += 0.05
        if has_group_by:
            score += 0.1
        if has_having:
            score += 0.1
        
        return min(1.0, score)
    
    def is_select_only(self, sql: str) -> bool:
        """Check if SQL contains only SELECT statement"""
        result = self.parse(sql)
        
        if not result["success"]:
            return False
        
        # Only SELECT is allowed
        allowed_types = ["SELECT"]
        return result["statement_type"] in allowed_types
    
    def get_statement_type(self, sql: str) -> Optional[str]:
        """Get the type of SQL statement"""
        result = self.parse(sql)
        return result.get("statement_type")
