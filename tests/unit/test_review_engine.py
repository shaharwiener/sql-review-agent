"""
Unit tests for SQLReviewEngine
"""
import pytest
from pathlib import Path
from review_engine import SQLReviewEngine


class TestSQLReviewEngine:
    """Test SQLReviewEngine class"""
    
    def test_init_with_existing_rules_file(self, rules_file):
        """Test initialization with existing rules file"""
        engine = SQLReviewEngine(rules_file)
        assert len(engine.rules) == 2
        assert engine.rules[0]['id'] == 'no_select_all'
    
    def test_init_without_rules_file(self, tmp_path):
        """Test initialization without rules file raises error"""
        missing_file = tmp_path / "missing.json"
        with pytest.raises(FileNotFoundError):
            SQLReviewEngine(missing_file)
    
    @pytest.mark.asyncio
    async def test_review_script_finds_violations(self, review_engine, sample_sql_select):
        """Test that review_script finds rule violations"""
        result = await review_engine.review_script(sample_sql_select)
        
        # SELECT * is a warning, not an error, so success is True (no errors)
        assert result['success'] == True  # No errors, only warnings
        assert len(result['violations']) == 0  # SELECT * is a warning, not error
        assert len(result['warnings']) > 0
        assert any('SELECT *' in w['message'] or 'select *' in w['message'].lower() for w in result['warnings'])
    
    @pytest.mark.asyncio
    async def test_review_script_finds_errors(self, review_engine):
        """Test that review_script finds error-level violations"""
        sql = "DROP TABLE Users"
        result = await review_engine.review_script(sql)
        
        assert result['success'] == False
        assert len(result['violations']) > 0
        assert any('DROP TABLE' in v['message'] for v in result['violations'])
    
    @pytest.mark.asyncio
    async def test_review_script_passes_clean_sql(self, review_engine):
        """Test that clean SQL passes validation"""
        sql = "SELECT id, name FROM Users WHERE id = 1"
        result = await review_engine.review_script(sql)
        
        assert result['success'] == True
        assert len(result['violations']) == 0
    
    def test_extract_tables_and_columns(self, review_engine):
        """Test table and column extraction"""
        sql = "SELECT id, name FROM dbo.Users JOIN Orders ON Users.id = Orders.user_id"
        metadata = review_engine.extract_tables_and_columns(sql)
        
        assert 'Users' in metadata['tables'] or 'dbo.Users' in metadata['tables']
        assert metadata['estimated_tables_count'] > 0
    
    def test_get_rules(self, review_engine):
        """Test getting rules"""
        rules = review_engine.get_rules()
        
        assert rules['success'] == True
        assert rules['rules_count'] == 2
        assert len(rules['rules']) == 2
    
    def test_reload_rules(self, review_engine, rules_file):
        """Test reloading rules"""
        count = review_engine.reload_rules()
        assert count == 2

