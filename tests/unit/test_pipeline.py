"""
Unit tests for ValidationPipeline
"""
import pytest
from validators import ValidationPipeline
from validators.rules_validation_step import RulesValidationStep
from validators.execution_plan_validation_step import ExecutionPlanValidationStep
from validators.row_count_validation_step import RowCountValidationStep
from review_engine import SQLReviewEngine


class TestValidationPipeline:
    """Test ValidationPipeline class"""
    
    @pytest.mark.asyncio
    async def test_pipeline_runs_all_steps(self, review_engine, config, sample_sql_select):
        """Test that pipeline runs all added steps"""
        pipeline = ValidationPipeline(config)
        pipeline.add_step(RulesValidationStep(review_engine))
        
        result = await pipeline.validate(sample_sql_select)
        
        assert "score" in result
        assert "passed" in result
        assert "issues" in result
        assert "summary" in result
        assert result["summary"]["steps_completed"] == 1
    
    @pytest.mark.asyncio
    async def test_pipeline_calculates_score(self, review_engine, config):
        """Test score calculation"""
        pipeline = ValidationPipeline(config)
        pipeline.add_step(RulesValidationStep(review_engine))
        
        # Clean SQL should score high
        result = await pipeline.validate("SELECT id, name FROM Users")
        assert result["score"] >= 8.0
        
        # SQL with errors should score low
        result = await pipeline.validate("DROP TABLE Users")
        assert result["score"] <= 7.0
    
    @pytest.mark.asyncio
    async def test_pipeline_categorizes_issues(self, review_engine, config):
        """Test that issues are properly categorized"""
        pipeline = ValidationPipeline(config)
        pipeline.add_step(RulesValidationStep(review_engine))
        
        result = await pipeline.validate("SELECT * FROM Users")
        
        assert "errors" in result["issues"]
        assert "warnings" in result["issues"]
        assert "recommendations" in result["issues"]
        assert result["summary"]["total_warnings"] > 0
    
    @pytest.mark.asyncio
    async def test_pipeline_handles_step_failure(self, review_engine, config):
        """Test that pipeline handles step failures gracefully"""
        from validators.base import ValidationStep
        
        class FailingStep(ValidationStep):
            async def validate(self, sql_script, database=None, context=None):
                from validators.base import ValidationResult, ValidationIssue
                raise Exception("Step failed")
        
        pipeline = ValidationPipeline(config)
        pipeline.add_step(RulesValidationStep(review_engine))
        pipeline.add_step(FailingStep())
        
        result = await pipeline.validate("SELECT id FROM Users")
        
        # Should still complete, but with error in issues
        assert "score" in result
        assert len(result["issues"]["errors"]) > 0
        assert any("failed" in str(i).lower() for i in result["issues"]["errors"])
    
    @pytest.mark.asyncio
    async def test_pipeline_with_multiple_steps(self, review_engine, config, mock_execution_plan_result):
        """Test pipeline with multiple validation steps"""
        async def mock_get_plan(query, db):
            return mock_execution_plan_result
        
        pipeline = ValidationPipeline(config)
        pipeline.add_step(RulesValidationStep(review_engine))
        pipeline.add_step(ExecutionPlanValidationStep(mock_get_plan))
        
        result = await pipeline.validate("SELECT * FROM Users", database="TestDB")
        
        assert result["summary"]["steps_completed"] == 2
        assert result["summary"]["steps_passed"] >= 0
    
    @pytest.mark.asyncio
    async def test_pipeline_score_bounds(self, review_engine, config):
        """Test that score is always between 1 and 10"""
        pipeline = ValidationPipeline(config)
        pipeline.add_step(RulesValidationStep(review_engine))
        
        # Test with many errors
        result = await pipeline.validate("DROP TABLE Users; DROP TABLE Orders; DROP TABLE Products")
        
        assert 1.0 <= result["score"] <= 10.0

