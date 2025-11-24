"""
Rules validation step - validates SQL scripts against configured rules.
"""
from typing import Dict, Any, Optional
from .base import ValidationStep, ValidationResult, ValidationIssue


class RulesValidationStep(ValidationStep):
    """Validates SQL script against configured rules"""
    
    def __init__(self, review_engine):
        """
        Initialize the rules validation step.
        
        Args:
            review_engine: Instance of SQLReviewEngine to use for rule validation
        """
        self.review_engine = review_engine
    
    async def validate(
        self,
        sql_script: str,
        database: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> ValidationResult:
        """Validate against rules"""
        issues = []
        
        result = await self.review_engine.review_script(
            sql_script=sql_script,
            database=database,
            context=context.get('context') if context else None
        )
        
        # Convert violations to issues
        for violation in result.get('violations', []):
            issues.append(ValidationIssue(
                step="rules",
                severity="error",
                message=violation.get('message', 'Rule violation'),
                explanation=violation.get('description', ''),
                line_number=violation.get('line_number'),
                sql_snippet=violation.get('sql_snippet')
            ))
        
        for warning in result.get('warnings', []):
            issues.append(ValidationIssue(
                step="rules",
                severity="warning",
                message=warning.get('message', 'Rule warning'),
                explanation=warning.get('description', ''),
                line_number=warning.get('line_number'),
                sql_snippet=warning.get('sql_snippet')
            ))
        
        for recommendation in result.get('recommendations', []):
            issues.append(ValidationIssue(
                step="rules",
                severity="info",
                message=recommendation.get('message', 'Recommendation'),
                explanation=recommendation.get('description', ''),
                line_number=recommendation.get('line_number'),
                sql_snippet=recommendation.get('sql_snippet')
            ))
        
        return ValidationResult(
            step="rules",
            passed=len([i for i in issues if i.severity == "error"]) == 0,
            issues=issues,
            metadata={"total_violations": len(result.get('violations', []))}
        )














