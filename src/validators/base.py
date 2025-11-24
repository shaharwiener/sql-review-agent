"""
Base classes for validation steps.
"""
from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ValidationIssue:
    """Represents a validation issue found in a SQL script"""
    step: str
    severity: str  # "error", "warning", "info"
    message: str
    explanation: str
    line_number: Optional[int] = None
    sql_snippet: Optional[str] = None
    fix_suggestion: Optional[str] = None


@dataclass
class ValidationResult:
    """Result of a validation step"""
    step: str
    passed: bool
    issues: List[ValidationIssue]
    metadata: Optional[Dict[str, Any]] = None


class ValidationStep(ABC):
    """Base class for validation steps"""
    
    @abstractmethod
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
            context: Optional context (e.g., schema info, execution plan, etc.)
        
        Returns:
            ValidationResult with issues found
        """
        pass














