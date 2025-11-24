"""
Pytest configuration and fixtures
"""
import pytest
import json
from pathlib import Path
from typing import Dict, Any
import sys

# Add src to path - handle both direct execution and pytest execution
project_root = Path(__file__).parent.parent
src_path = project_root / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from review_engine import SQLReviewEngine
from validators import ValidationPipeline


@pytest.fixture
def rules_file(tmp_path):
    """Create a temporary rules file for testing"""
    rules_data = {
        "rules": [
            {
                "id": "no_select_all",
                "name": "No SELECT *",
                "enabled": True,
                "severity": "warning",
                "pattern": "SELECT\\s+\\*\\s+FROM",
                "message": "Avoid using SELECT * - specify columns explicitly",
                "description": "SELECT * can cause performance issues"
            },
            {
                "id": "no_drop_table",
                "name": "No DROP TABLE",
                "enabled": True,
                "severity": "error",
                "pattern": "DROP\\s+TABLE",
                "message": "DROP TABLE statements are not allowed",
                "description": "Prevents accidental table deletion"
            }
        ]
    }
    rules_file = tmp_path / "test_rules.json"
    with open(rules_file, 'w') as f:
        json.dump(rules_data, f)
    return rules_file


@pytest.fixture
def config():
    """Default test configuration"""
    return {
        "validation": {
            "max_update_delete_rows": 10,
            "enable_execution_plan_check": True,
            "enable_row_count_check": True
        },
        "scoring": {
            "error_penalty": 3,
            "warning_penalty": 1,
            "recommendation_penalty": 0.5
        }
    }


@pytest.fixture
def review_engine(rules_file):
    """Create a review engine instance for testing"""
    return SQLReviewEngine(rules_file)


@pytest.fixture
def sample_sql_select():
    """Sample SELECT query"""
    return "SELECT * FROM Users WHERE id = 1"


@pytest.fixture
def sample_sql_update():
    """Sample UPDATE query"""
    return "UPDATE Users SET active = 1 WHERE id = 1"


@pytest.fixture
def sample_sql_delete():
    """Sample DELETE query"""
    return "DELETE FROM Users WHERE id = 1"


@pytest.fixture
def mock_execution_plan_result():
    """Mock execution plan result from SQL Server MCP"""
    return {
        "success": True,
        "plan": """
        <ShowPlanXML>
            <Batch>
                <Statements>
                    <StmtSimple>
                        <QueryPlan>
                            <RelOp>
                                <IndexScan>
                                    <TableScan />
                                </IndexScan>
                            </RelOp>
                        </QueryPlan>
                    </StmtSimple>
                </Statements>
            </Batch>
        </ShowPlanXML>
        """
    }


@pytest.fixture
def mock_row_count_result():
    """Mock row count result from SQL Server MCP"""
    return {
        "success": True,
        "data": [{"row_count": 5}],
        "row_count": 1
    }


@pytest.fixture
def mock_row_count_result_exceeded():
    """Mock row count result that exceeds limit"""
    return {
        "success": True,
        "data": [{"row_count": 15}],
        "row_count": 1
    }


@pytest.fixture
def mock_schema_info():
    """Mock schema information"""
    return {
        "success": True,
        "schema_info": {
            "tables": [
                {"name": "Users", "schema": "dbo"},
                {"name": "Orders", "schema": "dbo"}
            ]
        }
    }

