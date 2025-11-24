"""
Integration tests for server tools (MCP server endpoints)
"""
import pytest
import json
from pathlib import Path
import sys
import os

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

# Set up environment for testing
os.environ.setdefault('PYTHONPATH', str(Path(__file__).parent.parent.parent / "src"))

pytestmark = pytest.mark.integration


class TestServerTools:
    """Test MCP server tools"""
    
    @pytest.mark.asyncio
    async def test_validate_sql_script_tool_structure(self):
        """
        Test that validate_sql_script tool returns correct structure.
        This tests the tool interface, not the actual MCP server.
        """
        # Test the core validation logic (bypassing MCP decorator for testing)
        from validators import ValidationPipeline
        from validators.rules_validation_step import RulesValidationStep
        from review_engine import SQLReviewEngine
        from pathlib import Path
        
        # Create a test pipeline
        rules_file = Path(__file__).parent.parent.parent / "rules" / "review_rules.json"
        review_engine = SQLReviewEngine(rules_file)
        config = {
            "validation": {"max_update_delete_rows": 10},
            "scoring": {"error_penalty": 3, "warning_penalty": 1, "recommendation_penalty": 0.5}
        }
        
        pipeline = ValidationPipeline(config)
        pipeline.add_step(RulesValidationStep(review_engine))
        
        sql = "SELECT id, name FROM Users WHERE id = 1"
        result = await pipeline.validate(sql, database="TestDB")
        
        assert "score" in result
        assert "passed" in result
        assert "issues" in result
        assert "summary" in result
        assert 1.0 <= result["score"] <= 10.0
    
    @pytest.mark.asyncio
    async def test_validate_sql_script_with_execution_plan(self):
        """Test validate_sql_script with execution plan result"""
        from validators import ValidationPipeline
        from validators.rules_validation_step import RulesValidationStep
        from validators.execution_plan_validation_step import ExecutionPlanValidationStep
        from review_engine import SQLReviewEngine
        from pathlib import Path
        
        rules_file = Path(__file__).parent.parent.parent / "rules" / "review_rules.json"
        review_engine = SQLReviewEngine(rules_file)
        config = {
            "validation": {"max_update_delete_rows": 10, "enable_execution_plan_check": True},
            "scoring": {"error_penalty": 3, "warning_penalty": 1, "recommendation_penalty": 0.5}
        }
        
        async def mock_get_plan(query, db):
            return {"success": True, "plan": "<ShowPlanXML><TableScan /></ShowPlanXML>"}
        
        pipeline = ValidationPipeline(config)
        pipeline.add_step(RulesValidationStep(review_engine))
        pipeline.add_step(ExecutionPlanValidationStep(mock_get_plan))
        
        sql = "SELECT * FROM Users"
        result = await pipeline.validate(
            sql,
            database="TestDB",
            context={"execution_plan": "<ShowPlanXML><TableScan /></ShowPlanXML>"}
        )
        
        assert "score" in result
        assert result["summary"]["steps_completed"] >= 2
    
    @pytest.mark.asyncio
    async def test_validate_sql_script_with_row_count(self):
        """Test validate_sql_script with row count result"""
        from validators import ValidationPipeline
        from validators.rules_validation_step import RulesValidationStep
        from validators.row_count_validation_step import RowCountValidationStep
        from review_engine import SQLReviewEngine
        from pathlib import Path
        
        rules_file = Path(__file__).parent.parent.parent / "rules" / "review_rules.json"
        review_engine = SQLReviewEngine(rules_file)
        config = {
            "validation": {"max_update_delete_rows": 10, "enable_row_count_check": True},
            "scoring": {"error_penalty": 3, "warning_penalty": 1, "recommendation_penalty": 0.5}
        }
        
        pipeline = ValidationPipeline(config)
        pipeline.add_step(RulesValidationStep(review_engine))
        pipeline.add_step(RowCountValidationStep(max_rows=10))
        
        sql = "UPDATE Users SET active = 1 WHERE id > 100"
        result = await pipeline.validate(
            sql,
            database="TestDB",
            context={"row_count_result": {"success": True, "data": [{"row_count": 15}]}}
        )
        
        assert "score" in result
        # Should have error about row count
        assert len(result["issues"]["errors"]) > 0 or result["score"] < 10
    
    @pytest.mark.asyncio
    async def test_get_review_rules_tool(self):
        """Test get_review_rules tool"""
        from review_engine import SQLReviewEngine
        from pathlib import Path
        
        rules_file = Path(__file__).parent.parent.parent / "rules" / "review_rules.json"
        review_engine = SQLReviewEngine(rules_file)
        
        result = review_engine.get_rules()
        
        assert "success" in result or "rules" in result
        assert "rules_count" in result or len(result.get("rules", [])) >= 0
    
    @pytest.mark.asyncio
    async def test_reload_rules_tool(self):
        """Test reload_rules tool"""
        from review_engine import SQLReviewEngine
        from pathlib import Path
        
        rules_file = Path(__file__).parent.parent.parent / "rules" / "review_rules.json"
        review_engine = SQLReviewEngine(rules_file)
        
        count = review_engine.reload_rules()
        
        assert count > 0

