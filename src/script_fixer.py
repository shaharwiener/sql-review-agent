"""
Script fixer that attempts to fix common SQL issues.
"""
import re
from typing import Dict, Any, List


class ScriptFixer:
    """Attempts to fix SQL script issues"""
    
    def __init__(self):
        self.fixes_applied = []
    
    def fix_script(
        self,
        sql_script: str,
        issues: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Attempt to fix issues in the SQL script.
        
        Args:
            sql_script: Original SQL script
            issues: List of issues to fix
        
        Returns:
            Dictionary with fixed script and list of fixes applied
        """
        fixed_script = sql_script
        self.fixes_applied = []
        
        # Sort issues by line number (if available) to apply fixes in order
        issues_with_line = [i for i in issues if i.get('line_number')]
        issues_without_line = [i for i in issues if not i.get('line_number')]
        
        sorted_issues = sorted(issues_with_line, key=lambda x: x.get('line_number', 0))
        # Add issues without line numbers at the end
        sorted_issues.extend(issues_without_line)
        
        # Apply fixes for each issue
        for issue in sorted_issues:
            step = issue.get('step', '')
            message = issue.get('message', '')
            fix_suggestion = issue.get('fix_suggestion', '')
            
            # Apply fixes based on step and message
            if step == "rules":
                fixed_script = self._fix_rule_violation(fixed_script, issue)
            elif step == "row_count":
                fixed_script = self._fix_row_count_issue(fixed_script, issue)
            elif step == "execution_plan":
                # Execution plan issues are harder to auto-fix
                if fix_suggestion:
                    self.fixes_applied.append({
                        "issue": message,
                        "suggestion": fix_suggestion,
                        "auto_fixed": False
                    })
        
        return {
            "original_script": sql_script,
            "fixed_script": fixed_script,
            "fixes_applied": self.fixes_applied,
            "fixes_count": len(self.fixes_applied)
        }
    
    def _fix_rule_violation(self, sql_script: str, issue: Dict[str, Any]) -> str:
        """Fix a rule violation"""
        message = issue.get('message', '').lower()
        sql_snippet = issue.get('sql_snippet', '')
        
        # Fix SELECT *
        if 'select *' in message or 'select *' in sql_snippet.lower():
            # This is complex - would need schema info to know columns
            # For now, just note it
            self.fixes_applied.append({
                "issue": issue.get('message'),
                "suggestion": "Replace SELECT * with specific column names",
                "auto_fixed": False,
                "note": "Requires schema information to auto-fix"
            })
            return sql_script
        
        # Fix missing WHERE clause in UPDATE/DELETE
        if 'where clause' in message.lower() and ('update' in message.lower() or 'delete' in message.lower()):
            # Try to add a WHERE clause (but this is dangerous - we can't auto-fix safely)
            self.fixes_applied.append({
                "issue": issue.get('message'),
                "suggestion": "Add a WHERE clause to limit affected rows",
                "auto_fixed": False,
                "note": "Cannot auto-fix - WHERE clause must be specified manually"
            })
            return sql_script
        
        # Fix missing schema prefix
        if 'schema prefix' in message.lower():
            # Try to add dbo schema prefix
            lines = sql_script.split('\n')
            line_num = issue.get('line_number', 0) - 1
            if 0 <= line_num < len(lines):
                line = lines[line_num]
                # Add dbo. prefix to table names without schema
                fixed_line = re.sub(
                    r'\b(FROM|JOIN|INTO|UPDATE)\s+([a-zA-Z_][a-zA-Z0-9_]*)\b(?!\.)',
                    r'\1 dbo.\2',
                    line,
                    flags=re.IGNORECASE
                )
                if fixed_line != line:
                    lines[line_num] = fixed_line
                    self.fixes_applied.append({
                        "issue": issue.get('message'),
                        "suggestion": "Added dbo schema prefix",
                        "auto_fixed": True,
                        "line": line_num + 1
                    })
                    return '\n'.join(lines)
        
        return sql_script
    
    def _fix_row_count_issue(self, sql_script: str, issue: Dict[str, Any]) -> str:
        """Fix row count issue by adding TOP clause or more restrictive WHERE"""
        message = issue.get('message', '')
        fix_suggestion = issue.get('fix_suggestion', '')
        
        if 'would affect' in message.lower():
            # Try to add TOP clause to UPDATE/DELETE
            normalized = self._normalize_sql(sql_script)
            
            # Extract max rows from message - try multiple patterns
            max_rows_match = re.search(r'max allowed: (\d+)', message, re.IGNORECASE)
            if not max_rows_match:
                max_rows_match = re.search(r'\(max allowed: (\d+)\)', message, re.IGNORECASE)
            if not max_rows_match:
                max_rows_match = re.search(r'max.*?(\d+)', message, re.IGNORECASE)
            
            if max_rows_match:
                max_rows = max_rows_match.group(1)
                
                # Check if it's an UPDATE statement
                if re.search(r'\bUPDATE\b', normalized, re.IGNORECASE):
                    # Check if TOP already exists
                    if not re.search(r'\bUPDATE\s+TOP\s*\(', sql_script, re.IGNORECASE):
                        # Add TOP clause after UPDATE
                        fixed = re.sub(
                            r'\bUPDATE\b',
                            f'UPDATE TOP ({max_rows})',
                            sql_script,
                            count=1,
                            flags=re.IGNORECASE
                        )
                        if fixed != sql_script:
                            self.fixes_applied.append({
                                "issue": issue.get('message'),
                                "suggestion": f"Added TOP ({max_rows}) clause to limit affected rows",
                                "auto_fixed": True
                            })
                            return fixed
                
                # Check if it's a DELETE statement
                elif re.search(r'\bDELETE\b', normalized, re.IGNORECASE):
                    # Check if TOP already exists
                    if not re.search(r'\bDELETE\s+TOP\s*\(', sql_script, re.IGNORECASE):
                        # Add TOP clause - handle both "DELETE FROM" and "DELETE table"
                        fixed = re.sub(
                            r'\bDELETE\s+(?:FROM\s+)?',
                            f'DELETE TOP ({max_rows}) FROM ',
                            sql_script,
                            count=1,
                            flags=re.IGNORECASE
                        )
                        if fixed != sql_script:
                            self.fixes_applied.append({
                                "issue": issue.get('message'),
                                "suggestion": f"Added TOP ({max_rows}) clause to limit affected rows",
                                "auto_fixed": True
                            })
                            return fixed
        
        self.fixes_applied.append({
            "issue": issue.get('message'),
            "suggestion": fix_suggestion,
            "auto_fixed": False
        })
        return sql_script
    
    def _normalize_sql(self, sql: str) -> str:
        """Normalize SQL for pattern matching"""
        sql = re.sub(r'--.*?$', '', sql, flags=re.MULTILINE)
        sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.DOTALL)
        sql = re.sub(r'[ \t]+', ' ', sql)
        return sql

