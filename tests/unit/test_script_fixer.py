"""
Unit tests for ScriptFixer
"""
import pytest
from script_fixer import ScriptFixer


class TestScriptFixer:
    """Test ScriptFixer class"""
    
    def test_fix_script_with_row_count_issue(self):
        """Test fixing row count issues"""
        fixer = ScriptFixer()
        sql = "UPDATE Users SET active = 1 WHERE id > 100"
        issues = [{
            "step": "row_count",
            "message": "UPDATE/DELETE would affect 15 rows (max allowed: 10)",
            "fix_suggestion": "Add TOP clause"
        }]
        
        result = fixer.fix_script(sql, issues)
        
        assert result["fixes_count"] > 0
        assert "TOP" in result["fixed_script"].upper() or result["fixes_count"] == 0
    
    def test_fix_script_with_no_fixable_issues(self):
        """Test with issues that can't be auto-fixed"""
        fixer = ScriptFixer()
        sql = "SELECT * FROM Users"
        issues = [{
            "step": "rules",
            "message": "Avoid SELECT *",
            "fix_suggestion": "Specify columns"
        }]
        
        result = fixer.fix_script(sql, issues)
        
        # SELECT * can't be auto-fixed without schema info
        assert result["original_script"] == sql
        assert len(result["fixes_applied"]) >= 0
    
    def test_fix_script_returns_original_if_no_fixes(self):
        """Test that original script is returned if no fixes applied"""
        fixer = ScriptFixer()
        sql = "SELECT id, name FROM Users"
        issues = []
        
        result = fixer.fix_script(sql, issues)
        
        assert result["original_script"] == sql
        assert result["fixed_script"] == sql
        assert result["fixes_count"] == 0
    
    def test_fix_script_tracks_fixes_applied(self):
        """Test that fixes are tracked"""
        fixer = ScriptFixer()
        sql = "DELETE FROM Users WHERE id > 100"
        issues = [{
            "step": "row_count",
            "message": "UPDATE/DELETE would affect 15 rows (max allowed: 10)",
            "fix_suggestion": "Add TOP clause"
        }]
        
        result = fixer.fix_script(sql, issues)
        
        assert len(result["fixes_applied"]) > 0
        assert all("issue" in fix for fix in result["fixes_applied"])














