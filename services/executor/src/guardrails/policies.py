"""
Policy Checker
Enforces SQL security and compliance policies
"""

from typing import Dict, Any, List
import re


class PolicyChecker:
    """Check SQL against security and compliance policies"""
    
    def __init__(self):
        # Dangerous operations that are not allowed
        self.denylist_operations = [
            "DROP", "DELETE", "INSERT", "UPDATE", "ALTER", 
            "CREATE", "TRUNCATE", "REPLACE", "MERGE"
        ]
        
        # Dangerous functions
        self.denylist_functions = [
            "EXEC", "EXECUTE", "xp_", "sp_", 
            "LOAD_FILE", "INTO OUTFILE", "INTO DUMPFILE"
        ]
        
        # Allowed operations
        self.allowlist_operations = ["SELECT"]
    
    def check(self, sql: str) -> Dict[str, Any]:
        """Check SQL against all policies"""
        
        sql_upper = sql.upper()
        issues = []
        violations = []
        
        # Check for dangerous operations
        for op in self.denylist_operations:
            if re.search(rf'\b{op}\b', sql_upper):
                violations.append(f"Denied operation: {op}")
                issues.append(f"Query contains {op} which is not allowed")
        
        # Check for dangerous functions
        for func in self.denylist_functions:
            if func in sql_upper:
                violations.append(f"Denied function: {func}")
                issues.append(f"Query contains dangerous function {func}")
        
        # Check for multiple statements (prevent SQL injection)
        statements = [s.strip() for s in sql.split(';') if s.strip()]
        if len(statements) > 1:
            violations.append("Multiple statements detected")
            issues.append("Only single SELECT statement allowed")
        
        # Check for comment-based injection attempts
        if '--' in sql or '/*' in sql:
            # Comments are sometimes legitimate, but flag for review
            if 'xp_' in sql_upper or 'sp_' in sql_upper:
                violations.append("Potential SQL injection")
                issues.append("Suspicious comment pattern detected")
        
        # Policy compliance check
        allowed = len(violations) == 0
        
        return {
            "allowed": allowed,
            "violations": violations,
            "issues": issues,
            "policy_version": "1.0",
            "checks_performed": [
                "operation_allowlist",
                "function_denylist", 
                "single_statement",
                "injection_detection"
            ]
        }
    
    def check_cost_policy(self, estimated_bytes: int) -> Dict[str, Any]:
        """Check if query exceeds cost limits"""
        
        # Cost limits (in bytes processed)
        LIMITS = {
            "low": 1024 * 1024 * 1024,      # 1 GB
            "medium": 10 * 1024 * 1024 * 1024,  # 10 GB
            "high": 100 * 1024 * 1024 * 1024   # 100 GB
        }
        
        if estimated_bytes > LIMITS["high"]:
            return {
                "allowed": False,
                "reason": "Query exceeds maximum cost limit (100GB)",
                "limit": LIMITS["high"],
                "estimated": estimated_bytes
            }
        elif estimated_bytes > LIMITS["medium"]:
            return {
                "allowed": True,
                "requires_approval": True,
                "reason": "Query exceeds medium cost limit",
                "limit": LIMITS["medium"],
                "estimated": estimated_bytes
            }
        
        return {
            "allowed": True,
            "requires_approval": False,
            "estimated": estimated_bytes
        }
    
    def check_data_access_policy(self, tables: List[str], user_role: str) -> Dict[str, Any]:
        """Check if user has access to requested tables"""
        
        # Example: Role-based access control
        # In production, this would check against IAM or custom ACL
        RESTRICTED_TABLES = {
            "pii_data": ["admin", "analyst"],
            "financials": ["admin", "finance", "analyst"],
            "hr_data": ["admin", "hr"]
        }
        
        issues = []
        
        for table in tables:
            table_lower = table.lower()
            
            # Check for restricted tables
            for category, allowed_roles in RESTRICTED_TABLES.items():
                if category in table_lower:
                    if user_role not in allowed_roles:
                        issues.append(f"Access denied to {table} for role {user_role}")
        
        return {
            "allowed": len(issues) == 0,
            "issues": issues
        }
