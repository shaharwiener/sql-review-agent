"""
Row count validation step - validates UPDATE/DELETE operations don't affect too many rows.
"""
import json
import re
from typing import Dict, Any, List, Optional, Callable
from .base import ValidationStep, ValidationResult, ValidationIssue


class RowCountValidationStep(ValidationStep):
    """Validates UPDATE/DELETE statements don't affect too many rows"""
    
    def __init__(self, max_rows: int = 10, get_query_fn: Optional[Callable] = None):
        """
        Initialize the row count validation step.
        
        Args:
            max_rows: Maximum number of rows allowed for UPDATE/DELETE operations
            get_query_fn: Optional async function to execute queries.
                         Should accept (query: str, database: str) and return
                         Dict with 'success', 'data' keys.
        """
        self.max_rows = max_rows
        self.get_query_fn = get_query_fn
    
    async def validate(
        self,
        sql_script: str,
        database: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> ValidationResult:
        """Validate row count for UPDATE/DELETE"""
        issues = []
        
        # Check if script contains UPDATE or DELETE
        normalized_sql = self._normalize_sql(sql_script)
        has_update = bool(re.search(r'\bUPDATE\b', normalized_sql, re.IGNORECASE))
        has_delete = bool(re.search(r'\bDELETE\b', normalized_sql, re.IGNORECASE))
        
        if not (has_update or has_delete):
            return ValidationResult(
                step="row_count",
                passed=True,
                issues=[],
                metadata={"skipped": "No UPDATE or DELETE statements found"}
            )
        
        # Check if row count result is in context (from SQL Server MCP)
        if context and context.get('row_count_result'):
            try:
                count_data = context['row_count_result']
                if isinstance(count_data, str):
                    count_data = json.loads(count_data)
                
                if count_data.get('success') and count_data.get('data'):
                    row_count = count_data['data'][0].get('row_count', 0) if count_data['data'] else 0
                    
                    if row_count > self.max_rows:
                        issues.append(ValidationIssue(
                            step="row_count",
                            severity="error",
                            message=f"UPDATE/DELETE would affect {row_count} rows (max allowed: {self.max_rows})",
                            explanation=f"This operation would modify {row_count} rows, which exceeds the configured limit of {self.max_rows} rows.",
                            fix_suggestion=f"Add more restrictive WHERE clause conditions to limit affected rows to {self.max_rows} or fewer"
                        ))
                    return ValidationResult(
                        step="row_count",
                        passed=len([i for i in issues if i.severity == "error"]) == 0,
                        issues=issues
                    )
            except Exception as e:
                issues.append(ValidationIssue(
                    step="row_count",
                    severity="warning",
                    message=f"Could not parse row count result: {str(e)}",
                    explanation="Row count validation was attempted but failed to parse the result."
                ))
                return ValidationResult(
                    step="row_count",
                    passed=True,
                    issues=issues
                )
        
        if not self.get_query_fn or not database:
            # Can't validate without database connection
            return ValidationResult(
                step="row_count",
                passed=True,
                issues=[],
                metadata={"skipped": "Database connection not available"}
            )
        
        try:
            # Create a COUNT query to check affected rows
            # Extract table name from UPDATE/DELETE
            table_match = re.search(
                r'(?:UPDATE|DELETE\s+FROM)\s+(?:\[?(\w+)\]?\.)?\[?(\w+)\]?',
                normalized_sql,
                re.IGNORECASE
            )
            
            if table_match:
                schema = table_match.group(1)
                table = table_match.group(2)
                table_name = f"{schema}.{table}" if schema else table
                
                # Extract WHERE clause
                where_match = re.search(
                    r'\bWHERE\b(.+?)(?:\bORDER\b|\bGROUP\b|$)',
                    normalized_sql,
                    re.IGNORECASE | re.DOTALL
                )
                
                if where_match:
                    where_clause = where_match.group(1).strip()
                    count_query = f"SELECT COUNT(*) as row_count FROM {table_name} WHERE {where_clause}"
                else:
                    # No WHERE clause - this should be caught by rules validation
                    count_query = f"SELECT COUNT(*) as row_count FROM {table_name}"
                
                # Execute count query
                count_result = await self.get_query_fn(count_query, database)
                
                if count_result and count_result.get('success') and count_result.get('data'):
                    row_count = count_result['data'][0].get('row_count', 0) if count_result['data'] else 0
                    
                    if row_count > self.max_rows:
                        issues.append(ValidationIssue(
                            step="row_count",
                            severity="error",
                            message=f"UPDATE/DELETE would affect {row_count} rows (max allowed: {self.max_rows})",
                            explanation=f"This operation would modify {row_count} rows, which exceeds the configured limit of {self.max_rows} rows.",
                            fix_suggestion=f"Add more restrictive WHERE clause conditions to limit affected rows to {self.max_rows} or fewer"
                        ))
                else:
                    issues.append(ValidationIssue(
                        step="row_count",
                        severity="warning",
                        message="Could not determine affected row count",
                        explanation="Row count validation was attempted but the query failed or returned no results."
                    ))
        
        except Exception as e:
            issues.append(ValidationIssue(
                step="row_count",
                severity="warning",
                message=f"Row count validation failed: {str(e)}",
                explanation="Could not validate the number of rows that would be affected."
            ))
        
        return ValidationResult(
            step="row_count",
            passed=len([i for i in issues if i.severity == "error"]) == 0,
            issues=issues
        )
    
    def _normalize_sql(self, sql: str) -> str:
        """Normalize SQL for pattern matching"""
        sql = re.sub(r'--.*?$', '', sql, flags=re.MULTILINE)
        sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.DOTALL)
        sql = re.sub(r'[ \t]+', ' ', sql)
        return sql














