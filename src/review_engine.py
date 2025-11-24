"""
SQL Review Engine
Reviews SQL scripts against DBA-defined rules.
Can integrate with SQL Server MCP for schema-aware validation.
"""
import json
import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Callable, Awaitable
from dataclasses import dataclass


@dataclass
class RuleViolation:
    """Represents a rule violation found in a SQL script"""
    rule_id: str
    rule_name: str
    severity: str  # "error", "warning", "info"
    message: str
    line_number: Optional[int] = None
    column_number: Optional[int] = None
    sql_snippet: Optional[str] = None


class SQLReviewEngine:
    """
    Engine for reviewing SQL scripts against configurable rules.
    """
    
    def __init__(
        self, 
        rules_file: Path,
        sql_server_validator: Optional[Callable[[str, Optional[str]], Awaitable[Dict[str, Any]]]] = None
    ):
        """
        Initialize the review engine with a rules file.
        
        Args:
            rules_file: Path to the JSON file containing review rules
            sql_server_validator: Optional async function to validate SQL against SQL Server MCP.
                                 Should accept (sql_script, database) and return validation results.
        """
        self.rules_file = Path(rules_file)
        self.rules: List[Dict[str, Any]] = []
        self.sql_server_validator = sql_server_validator
        self.load_rules()
    
    def load_rules(self) -> None:
        """Load rules from the rules file"""
        if not self.rules_file.exists():
            raise FileNotFoundError(
                f"Rules file not found: {self.rules_file}. "
                f"Please create a review_rules.json file in the rules directory."
            )
        
        try:
            with open(self.rules_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.rules = data.get('rules', [])
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in rules file: {e}")
        except Exception as e:
            raise RuntimeError(f"Failed to load rules file: {e}")
    
    async def review_script(
        self,
        sql_script: str,
        database: Optional[str] = None,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Review a SQL script against all enabled rules.
        
        Args:
            sql_script: The SQL script to review
            database: Optional database name for context-specific validation
            context: Optional context information (e.g., "production", "staging")
        
        Returns:
            Dictionary containing review results with violations, warnings, and recommendations
        """
        violations: List[Dict[str, Any]] = []
        warnings: List[Dict[str, Any]] = []
        recommendations: List[Dict[str, Any]] = []
        
        # Normalize SQL script (remove comments for pattern matching)
        normalized_sql = self._normalize_sql(sql_script)
        lines = sql_script.split('\n')
        
        # Apply each enabled rule
        for rule in self.rules:
            if not rule.get('enabled', True):
                continue
            
            rule_id = rule.get('id', 'unknown')
            rule_name = rule.get('name', 'Unknown Rule')
            severity = rule.get('severity', 'warning')
            pattern = rule.get('pattern')
            message = rule.get('message', 'Rule violation detected')
            
            if not pattern:
                continue
            
            # Find all matches
            matches = list(re.finditer(pattern, normalized_sql, re.IGNORECASE | re.MULTILINE))
            
            for match in matches:
                # Find line number
                line_num = normalized_sql[:match.start()].count('\n') + 1
                col_num = match.start() - normalized_sql.rfind('\n', 0, match.start()) - 1
                
                # Get SQL snippet (context around the match)
                start = max(0, match.start() - 50)
                end = min(len(normalized_sql), match.end() + 50)
                sql_snippet = normalized_sql[start:end].strip()
                
                violation = {
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "severity": severity,
                    "message": message,
                    "line_number": line_num,
                    "column_number": col_num,
                    "sql_snippet": sql_snippet,
                    "description": rule.get('description', '')
                }
                
                if severity == 'error':
                    violations.append(violation)
                elif severity == 'warning':
                    warnings.append(violation)
                else:
                    recommendations.append(violation)
        
        # Additional context-specific checks
        if context == 'production':
            # Stricter rules for production
            pass
        
        # SQL Server MCP integration: Validate against actual database schema if validator is available
        sql_server_violations = []
        if self.sql_server_validator and database:
            try:
                sql_server_result = await self.sql_server_validator(sql_script, database)
                if sql_server_result and not sql_server_result.get('success', True):
                    # Add SQL Server validation errors as violations
                    sql_errors = sql_server_result.get('errors', [])
                    for error in sql_errors:
                        sql_server_violations.append({
                            "rule_id": "sql_server_validation",
                            "rule_name": "SQL Server Validation Error",
                            "severity": "error",
                            "message": error.get('message', 'SQL Server validation failed'),
                            "line_number": error.get('line_number'),
                            "column_number": error.get('column_number'),
                            "sql_snippet": error.get('sql_snippet'),
                            "description": "Validation error from SQL Server MCP"
                        })
            except Exception as e:
                # If SQL Server validation fails, add as warning
                warnings.append({
                    "rule_id": "sql_server_validation_error",
                    "rule_name": "SQL Server Validation Unavailable",
                    "severity": "warning",
                    "message": f"Could not validate against SQL Server: {str(e)}",
                    "description": "SQL Server MCP validation was attempted but failed"
                })
        
        # Combine pattern-based violations with SQL Server violations
        all_violations = violations + sql_server_violations
        
        return {
            "success": len(all_violations) == 0,
            "violations": all_violations,
            "warnings": warnings,
            "recommendations": recommendations,
            "summary": {
                "total_violations": len(all_violations),
                "total_warnings": len(warnings),
                "total_recommendations": len(recommendations),
                "database": database,
                "context": context,
                "sql_server_validated": self.sql_server_validator is not None and database is not None
            }
        }
    
    def _normalize_sql(self, sql: str) -> str:
        """
        Normalize SQL for pattern matching.
        Removes comments and normalizes whitespace.
        """
        # Remove single-line comments (-- ...)
        sql = re.sub(r'--.*?$', '', sql, flags=re.MULTILINE)
        
        # Remove multi-line comments (/* ... */)
        sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.DOTALL)
        
        # Normalize whitespace (but keep newlines for line number tracking)
        sql = re.sub(r'[ \t]+', ' ', sql)
        
        return sql
    
    def get_rules(self) -> Dict[str, Any]:
        """
        Get all configured rules.
        
        Returns:
            Dictionary containing all rules
        """
        return {
            "success": True,
            "rules": self.rules,
            "rules_count": len(self.rules),
            "enabled_count": sum(1 for r in self.rules if r.get('enabled', True))
        }
    
    def reload_rules(self) -> int:
        """
        Reload rules from the rules file.
        
        Returns:
            Number of rules loaded
        """
        self.load_rules()
        return len(self.rules)
    
    def extract_tables_and_columns(self, sql_script: str) -> Dict[str, Any]:
        """
        Extract table and column names from SQL script for schema validation.
        This can be used with SQL Server MCP to validate against actual schema.
        
        Args:
            sql_script: The SQL script to analyze
            
        Returns:
            Dictionary with tables and columns found in the script
        """
        normalized_sql = self._normalize_sql(sql_script)
        
        # Extract table names from FROM and JOIN clauses
        table_pattern = r'(?:FROM|JOIN|INTO|UPDATE)\s+(?:\[?(\w+)\]?\.)?\[?(\w+)\]?(?:\s+AS\s+\w+)?'
        tables = set()
        for match in re.finditer(table_pattern, normalized_sql, re.IGNORECASE):
            schema = match.group(1)
            table = match.group(2)
            if schema:
                tables.add(f"{schema}.{table}")
            else:
                tables.add(table)
        
        # Extract column names from SELECT, WHERE, ORDER BY, GROUP BY
        column_pattern = r'\b([a-zA-Z_][a-zA-Z0-9_]*)\s*(?:,|FROM|WHERE|ORDER|GROUP|HAVING|AS|$)'
        columns = set()
        for match in re.finditer(column_pattern, normalized_sql, re.IGNORECASE):
            col = match.group(1)
            # Filter out SQL keywords
            if col.upper() not in ['SELECT', 'FROM', 'WHERE', 'ORDER', 'BY', 'GROUP', 'HAVING', 'AS', 'AND', 'OR', 'IN', 'EXISTS']:
                columns.add(col)
        
        return {
            "tables": sorted(list(tables)),
            "columns": sorted(list(columns)),
            "estimated_tables_count": len(tables),
            "estimated_columns_count": len(columns)
        }

