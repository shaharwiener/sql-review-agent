"""
Unit tests for RowCountValidationStep
"""
import pytest
from validators.row_count_validation_step import RowCountValidationStep


class TestRowCountValidationStep:
    """Test RowCountValidationStep class"""
    
    @pytest.mark.asyncio
    async def test_validate_skips_non_update_delete(self):
        """Test that SELECT statements are skipped"""
        step = RowCountValidationStep(max_rows=10)
        sql = "SELECT * FROM Users"
        
        result = await step.validate(sql)
        
        assert result.step == "row_count"
        assert result.passed == True
        assert result.metadata["skipped"] == "No UPDATE or DELETE statements found"
    
    @pytest.mark.asyncio
    async def test_validate_with_context_row_count(self, mock_row_count_result):
        """Test validation using row count from context"""
        step = RowCountValidationStep(max_rows=10)
        sql = "UPDATE Users SET active = 1 WHERE id = 1"
        context = {"row_count_result": mock_row_count_result}
        
        result = await step.validate(sql, context=context)
        
        assert result.step == "row_count"
        assert result.passed == True  # 5 rows < 10 max
        assert len(result.issues) == 0
    
    @pytest.mark.asyncio
    async def test_validate_exceeds_max_rows(self, mock_row_count_result_exceeded):
        """Test validation when row count exceeds limit"""
        step = RowCountValidationStep(max_rows=10)
        sql = "UPDATE Users SET active = 1 WHERE id > 100"
        context = {"row_count_result": mock_row_count_result_exceeded}
        
        result = await step.validate(sql, context=context)
        
        assert result.step == "row_count"
        assert result.passed == False  # 15 rows > 10 max
        assert len(result.issues) > 0
        assert any("would affect 15 rows" in i.message for i in result.issues)
        assert any(i.severity == "error" for i in result.issues)
    
    @pytest.mark.asyncio
    async def test_validate_with_query_function(self):
        """Test validation using query function"""
        async def mock_get_query(query, db):
            return {
                "success": True,
                "data": [{"row_count": 5}]
            }
        
        step = RowCountValidationStep(max_rows=10, get_query_fn=mock_get_query)
        sql = "UPDATE Users SET active = 1 WHERE id = 1"
        
        result = await step.validate(sql, database="TestDB")
        
        assert result.step == "row_count"
        assert result.passed == True
    
    @pytest.mark.asyncio
    async def test_validate_delete_statement(self, mock_row_count_result):
        """Test validation with DELETE statement"""
        step = RowCountValidationStep(max_rows=10)
        sql = "DELETE FROM Users WHERE id = 1"
        context = {"row_count_result": mock_row_count_result}
        
        result = await step.validate(sql, context=context)
        
        assert result.step == "row_count"
        assert result.passed == True
    
    @pytest.mark.asyncio
    async def test_validate_no_database_connection(self):
        """Test validation without database connection"""
        step = RowCountValidationStep(max_rows=10)
        sql = "UPDATE Users SET active = 1"
        
        result = await step.validate(sql)
        
        assert result.step == "row_count"
        assert result.passed == True
        assert result.metadata["skipped"] == "Database connection not available"
    
    @pytest.mark.asyncio
    async def test_validate_handles_invalid_result(self):
        """Test handling of invalid row count result"""
        step = RowCountValidationStep(max_rows=10)
        sql = "UPDATE Users SET active = 1"
        context = {"row_count_result": {"success": False}}
        
        result = await step.validate(sql, context=context)
        
        assert result.step == "row_count"
        # Should handle gracefully
        assert result.passed == True














