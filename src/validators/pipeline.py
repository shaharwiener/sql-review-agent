"""
Validation pipeline that orchestrates multiple validation steps.
"""
from typing import Dict, Any, List, Optional
from .base import ValidationStep, ValidationIssue, ValidationResult


class ValidationPipeline:
    """Orchestrates multiple validation steps"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.steps: List[ValidationStep] = []
    
    def add_step(self, step: ValidationStep):
        """Add a validation step to the pipeline"""
        self.steps.append(step)
    
    async def validate(
        self,
        sql_script: str,
        database: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Run all validation steps and return comprehensive results.
        
        Returns:
            Dictionary with validation results, score, and issues
        """
        all_issues: List[ValidationIssue] = []
        step_results: List[Dict[str, Any]] = []
        
        for step in self.steps:
            try:
                result = await step.validate(sql_script, database, context)
                step_results.append({
                    "step": result.step,
                    "passed": result.passed,
                    "issues_count": len(result.issues),
                    "metadata": result.metadata
                })
                all_issues.extend(result.issues)
            except Exception as e:
                all_issues.append(ValidationIssue(
                    step=step.__class__.__name__,
                    severity="error",
                    message=f"Validation step failed: {str(e)}",
                    explanation=f"The {step.__class__.__name__} validation step encountered an error."
                ))
        
        # Calculate score (1-10)
        score = self._calculate_score(all_issues)
        
        # Categorize issues
        errors = [i for i in all_issues if i.severity == "error"]
        warnings = [i for i in all_issues if i.severity == "warning"]
        recommendations = [i for i in all_issues if i.severity == "info"]
        
        return {
            "score": score,
            "passed": len(errors) == 0,
            "issues": {
                "errors": [self._issue_to_dict(e) for e in errors],
                "warnings": [self._issue_to_dict(w) for w in warnings],
                "recommendations": [self._issue_to_dict(r) for r in recommendations]
            },
            "summary": {
                "total_errors": len(errors),
                "total_warnings": len(warnings),
                "total_recommendations": len(recommendations),
                "steps_completed": len(step_results),
                "steps_passed": sum(1 for s in step_results if s['passed'])
            },
            "step_results": step_results
        }
    
    def _calculate_score(self, issues: List[ValidationIssue]) -> float:
        """Calculate score from 1-10 based on issues"""
        scoring_config = self.config.get('scoring', {})
        
        score = 10.0
        
        for issue in issues:
            if issue.severity == "error":
                score -= scoring_config.get('error_penalty', 3)
            elif issue.severity == "warning":
                score -= scoring_config.get('warning_penalty', 1)
            elif issue.severity == "info":
                score -= scoring_config.get('recommendation_penalty', 0.5)
        
        # Ensure score is between 1 and 10
        return max(1.0, min(10.0, score))
    
    def _issue_to_dict(self, issue: ValidationIssue) -> Dict[str, Any]:
        """Convert ValidationIssue to dictionary"""
        return {
            "step": issue.step,
            "severity": issue.severity,
            "message": issue.message,
            "explanation": issue.explanation,
            "line_number": issue.line_number,
            "sql_snippet": issue.sql_snippet,
            "fix_suggestion": issue.fix_suggestion
        }














