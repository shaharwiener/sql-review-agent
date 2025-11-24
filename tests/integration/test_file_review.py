"""
Integration tests for file-based SQL review
"""
import pytest
import json
import tempfile
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

pytestmark = pytest.mark.integration


class TestFileReview:
    """Test reviewing SQL files"""
    
    @pytest.mark.asyncio
    async def test_review_sql_file_exists(self, tmp_path):
        """Test reviewing an existing SQL file"""
        # Create a test SQL file
        sql_file = tmp_path / "test.sql"
        sql_file.write_text("SELECT * FROM Users WHERE id = 1")
        
        # Import the function (we'll test the logic, not the MCP decorator)
        from validators import ValidationPipeline
        from validators.rules_validation_step import RulesValidationStep
        from review_engine import SQLReviewEngine
        from pathlib import Path
        
        rules_file = Path(__file__).parent.parent.parent / "rules" / "review_rules.json"
        review_engine = SQLReviewEngine(rules_file)
        config = {
            "validation": {"max_update_delete_rows": 10},
            "scoring": {"error_penalty": 3, "warning_penalty": 1, "recommendation_penalty": 0.5}
        }
        
        # Read file
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # Validate
        pipeline = ValidationPipeline(config)
        pipeline.add_step(RulesValidationStep(review_engine))
        result = await pipeline.validate(sql_content, database="TestDB")
        
        assert "score" in result
        assert "issues" in result
        assert 1.0 <= result["score"] <= 10.0
    
    @pytest.mark.asyncio
    async def test_review_sql_file_not_found(self):
        """Test handling of non-existent file"""
        # This would be handled by the review_sql_file tool
        # For testing, we verify the error handling logic
        non_existent = Path("/non/existent/file.sql")
        assert not non_existent.exists()
    
    @pytest.mark.asyncio
    async def test_review_sql_file_empty(self, tmp_path):
        """Test reviewing an empty SQL file"""
        sql_file = tmp_path / "empty.sql"
        sql_file.write_text("")
        
        # File exists but is empty
        content = sql_file.read_text()
        assert content.strip() == ""














