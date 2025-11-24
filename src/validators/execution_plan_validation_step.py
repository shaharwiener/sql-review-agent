"""
Execution plan validation step - validates execution plans for performance issues.
"""
import re
from typing import Dict, Any, List, Optional, Callable
from .base import ValidationStep, ValidationResult, ValidationIssue


class ExecutionPlanValidationStep(ValidationStep):
    """Validates execution plan for performance issues"""
    
    def __init__(self, get_execution_plan_fn: Optional[Callable] = None):
        """
        Initialize the execution plan validation step.
        
        Args:
            get_execution_plan_fn: Optional async function to get execution plan.
                                  Should accept (query: str, database: str) and return
                                  Dict with 'success' and 'plan' keys.
        """
        self.get_execution_plan_fn = get_execution_plan_fn
    
    async def validate(
        self,
        sql_script: str,
        database: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> ValidationResult:
        """Validate execution plan"""
        issues = []
        
        try:
            # Get execution plan from context first
            execution_plan = context.get('execution_plan') if context else None
            
            # If not in context and function provided, try to get it
            if not execution_plan and self.get_execution_plan_fn and database:
                plan_result = await self.get_execution_plan_fn(sql_script, database)
                if plan_result and plan_result.get('success'):
                    execution_plan = plan_result.get('plan')
            
            if not execution_plan:
                return ValidationResult(
                    step="execution_plan",
                    passed=True,
                    issues=[],
                    metadata={"skipped": "No execution plan available"}
                )
            
            if execution_plan:
                # Analyze execution plan for issues
                plan_str = execution_plan if isinstance(execution_plan, str) else str(execution_plan)
                
                # Check for table scans (check for both "Table Scan" and XML tag "TableScan")
                if ('Table Scan' in plan_str or 'TableScan' in plan_str or 
                    'Clustered Index Scan' in plan_str or 'ClusteredIndexScan' in plan_str):
                    issues.append(ValidationIssue(
                        step="execution_plan",
                        severity="warning",
                        message="Table scan detected in execution plan",
                        explanation="Table scans can be slow on large tables. Consider adding indexes or improving WHERE clause selectivity.",
                        fix_suggestion="Add appropriate indexes or refine WHERE clause conditions"
                    ))
                
                # Check for missing index warnings
                if 'Missing Index' in plan_str or 'Index Scan' not in plan_str:
                    # Only warn if it's a SELECT query
                    if re.search(r'\bSELECT\b', sql_script, re.IGNORECASE):
                        issues.append(ValidationIssue(
                            step="execution_plan",
                            severity="info",
                            message="Consider adding indexes for better performance",
                            explanation="The execution plan suggests indexes could improve query performance.",
                            fix_suggestion="Review execution plan and add recommended indexes"
                        ))
                
                # Check for expensive operations
                if 'Sort' in plan_str or 'Hash Match' in plan_str:
                    issues.append(ValidationIssue(
                        step="execution_plan",
                        severity="info",
                        message="Expensive operations detected (Sort/Hash Match)",
                        explanation="These operations can be expensive. Consider optimizing the query structure.",
                        fix_suggestion="Review query structure and consider using indexes to avoid sorting"
                    ))
            
        except Exception as e:
            issues.append(ValidationIssue(
                step="execution_plan",
                severity="warning",
                message=f"Could not analyze execution plan: {str(e)}",
                explanation="Execution plan validation was attempted but failed."
            ))
        
        return ValidationResult(
            step="execution_plan",
            passed=len([i for i in issues if i.severity == "error"]) == 0,
            issues=issues
        )

