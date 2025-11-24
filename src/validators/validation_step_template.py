"""
Template for creating a new validation step.
Copy this file and modify it to create your own validation step.

To use:
1. Copy this file to src/validators/your_validation_step.py
2. Rename the class to match your validation purpose
3. Implement the validate() method
4. Import and add it to the pipeline in src/server.py
"""
from typing import Dict, Any, List, Optional
from .base import ValidationStep, ValidationResult, ValidationIssue


class MyCustomValidationStep(ValidationStep):
    """
    Description of what this validation step does.
    
    Example: Validates that all table names use schema prefixes.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize your validation step.
        
        Args:
            config: Optional configuration dictionary from config.json
        """
        self.config = config or {}
        # Extract any configuration values you need
        self.enabled = self.config.get('validation', {}).get('enable_my_custom_check', True)
        self.threshold = self.config.get('validation', {}).get('my_custom_threshold', 100)
    
    async def validate(
        self,
        sql_script: str,
        database: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> ValidationResult:
        """
        Validate a SQL script.
        
        Args:
            sql_script: The SQL script to validate
            database: Optional database name
            context: Optional context (can contain execution_plan, schema_info, row_count_result, etc.)
        
        Returns:
            ValidationResult with issues found
        """
        issues = []
        
        # Skip validation if disabled
        if not self.enabled:
            return ValidationResult(
                step="my_custom_step",
                passed=True,
                issues=[],
                metadata={"skipped": "Step disabled in configuration"}
            )
        
        # TODO: Implement your validation logic here
        # Example validation patterns:
        
        # 1. Pattern matching in SQL
        # import re
        # if re.search(r'YOUR_PATTERN', sql_script, re.IGNORECASE):
        #     issues.append(ValidationIssue(...))
        
        # 2. Using context data (e.g., from SQL Server MCP)
        # schema_info = context.get('schema_info') if context else None
        # if schema_info:
        #     # Validate against schema
        
        # 3. Using database parameter
        # if database:
        #     # Make database-specific validations
        
        # Example: Add an issue if a pattern is found
        if "EXAMPLE_PATTERN" in sql_script.upper():
            issues.append(ValidationIssue(
                step="my_custom_step",
                severity="error",  # Choose: "error", "warning", or "info"
                message="Short, clear message about the issue",
                explanation="Detailed explanation of why this is a problem and what the impact is. "
                           "This helps developers understand the issue better.",
                line_number=None,  # Optional: calculate line number if possible
                sql_snippet=None,  # Optional: include relevant SQL snippet
                fix_suggestion="Optional suggestion on how to fix this issue"
            ))
        
        # Return validation result
        # passed = True if no errors found, False otherwise
        return ValidationResult(
            step="my_custom_step",  # Use a unique, descriptive step name
            passed=len([i for i in issues if i.severity == "error"]) == 0,
            issues=issues,
            metadata={
                "optional": "Any additional metadata about the validation",
                "tables_checked": 0,  # Example metadata
                "issues_found": len(issues)
            }
        )


# To use this step, add it to src/server.py in the validate_sql_script function:
#
# from validators.your_validation_step import MyCustomValidationStep
# pipeline.add_step(MyCustomValidationStep(config))
#
# Or with custom initialization:
#
# pipeline.add_step(MyCustomValidationStep(config={'validation': {'my_custom_threshold': 50}}))














