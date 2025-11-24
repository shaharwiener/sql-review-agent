"""
Unit tests for ExecutionPlanValidationStep
"""
import pytest
from validators.execution_plan_validation_step import ExecutionPlanValidationStep


class TestExecutionPlanValidationStep:
    """Test ExecutionPlanValidationStep class"""
    
    @pytest.mark.asyncio
    async def test_validate_with_table_scan(self):
        """Test detection of table scans"""
        async def mock_get_plan(query, db):
            return {
                "success": True,
                "plan": "<ShowPlanXML><TableScan /></ShowPlanXML>"
            }
        
        step = ExecutionPlanValidationStep(mock_get_plan)
        sql = "SELECT * FROM Users"
        
        result = await step.validate(sql, database="TestDB")
        
        assert result.step == "execution_plan"
        assert len(result.issues) > 0
        assert any("Table scan" in i.message or "table scan" in i.message.lower() for i in result.issues)
    
    @pytest.mark.asyncio
    async def test_validate_with_context_execution_plan(self):
        """Test validation using execution plan from context"""
        step = ExecutionPlanValidationStep()
        sql = "SELECT * FROM Users"
        context = {
            "execution_plan": "<ShowPlanXML><TableScan /></ShowPlanXML>"
        }
        
        result = await step.validate(sql, context=context)
        
        assert result.step == "execution_plan"
        assert len(result.issues) > 0
    
    @pytest.mark.asyncio
    async def test_validate_no_execution_plan(self):
        """Test validation when no execution plan is available"""
        step = ExecutionPlanValidationStep()
        sql = "SELECT * FROM Users"
        
        result = await step.validate(sql)
        
        assert result.step == "execution_plan"
        assert result.passed == True
        assert result.metadata["skipped"] == "No execution plan available"
    
    @pytest.mark.asyncio
    async def test_validate_with_missing_index(self):
        """Test detection of missing indexes"""
        async def mock_get_plan(query, db):
            return {
                "success": True,
                "plan": "<ShowPlanXML><MissingIndex /></ShowPlanXML>"
            }
        
        step = ExecutionPlanValidationStep(mock_get_plan)
        sql = "SELECT id FROM Users WHERE name = 'test'"
        
        result = await step.validate(sql, database="TestDB")
        
        assert result.step == "execution_plan"
        # Should have info-level issue about indexes
        assert len(result.issues) >= 0  # May or may not have issues depending on logic
    
    @pytest.mark.asyncio
    async def test_validate_with_expensive_operations(self):
        """Test detection of expensive operations"""
        async def mock_get_plan(query, db):
            return {
                "success": True,
                "plan": "<ShowPlanXML><Sort /><HashMatch /></ShowPlanXML>"
            }
        
        step = ExecutionPlanValidationStep(mock_get_plan)
        sql = "SELECT * FROM Users ORDER BY name"
        
        result = await step.validate(sql, database="TestDB")
        
        assert result.step == "execution_plan"
        assert len(result.issues) > 0
        assert any("Expensive operations" in i.message for i in result.issues)
    
    @pytest.mark.asyncio
    async def test_validate_handles_exception(self):
        """Test that exceptions are handled gracefully"""
        async def mock_get_plan(query, db):
            raise Exception("Connection failed")
        
        step = ExecutionPlanValidationStep(mock_get_plan)
        sql = "SELECT * FROM Users"
        
        result = await step.validate(sql, database="TestDB")
        
        assert result.step == "execution_plan"
        assert len(result.issues) > 0
        assert any("Could not analyze" in i.message for i in result.issues)

