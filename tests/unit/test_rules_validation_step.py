"""
Unit tests for RulesValidationStep
"""
import pytest
from validators.rules_validation_step import RulesValidationStep
from review_engine import SQLReviewEngine


class TestRulesValidationStep:
    """Test RulesValidationStep class"""
    
    @pytest.mark.asyncio
    async def test_validate_finds_violations(self, review_engine):
        """Test that validation finds rule violations"""
        step = RulesValidationStep(review_engine)
        sql = "SELECT * FROM Users"
        
        result = await step.validate(sql)
        
        assert result.step == "rules"
        assert result.passed == True  # SELECT * is warning, not error
        assert len(result.issues) > 0
        assert any(i.severity == "warning" for i in result.issues)
    
    @pytest.mark.asyncio
    async def test_validate_finds_errors(self, review_engine):
        """Test that validation finds errors"""
        step = RulesValidationStep(review_engine)
        sql = "DROP TABLE Users"
        
        result = await step.validate(sql)
        
        assert result.step == "rules"
        assert result.passed == False  # DROP TABLE is an error
        assert len(result.issues) > 0
        assert any(i.severity == "error" for i in result.issues)
    
    @pytest.mark.asyncio
    async def test_validate_passes_clean_sql(self, review_engine):
        """Test that clean SQL passes"""
        step = RulesValidationStep(review_engine)
        sql = "SELECT id, name FROM Users WHERE id = 1"
        
        result = await step.validate(sql)
        
        assert result.step == "rules"
        assert result.passed == True
        assert len([i for i in result.issues if i.severity == "error"]) == 0
    
    @pytest.mark.asyncio
    async def test_validate_with_context(self, review_engine):
        """Test validation with context"""
        step = RulesValidationStep(review_engine)
        sql = "SELECT * FROM Users"
        context = {"context": "production"}
        
        result = await step.validate(sql, context=context)
        
        assert result.step == "rules"
        assert result.metadata is not None














