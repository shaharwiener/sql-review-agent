# SQL Review Agent

A comprehensive SQL script validation agent for Cursor that uses DBA-defined rules and SQL Server MCP integration to validate SQL scripts. Review SQL files directly in your IDE with automatic scoring, issue detection, and fixes.

## Features

- ✅ **Rule-based Validation**: Validates against 50+ configurable rules
- ✅ **Execution Plan Analysis**: Checks for performance issues (requires SQL Server MCP)
- ✅ **Row Count Validation**: Ensures UPDATE/DELETE operations don't affect too many rows
- ✅ **Scoring System**: Provides a score from 1-10 (10 is perfect)
- ✅ **Auto-fixing**: Automatically fixes common issues
- ✅ **File-based Review**: Review SQL files directly from your workspace
- ✅ **Extensible**: Easy to add new validation steps

## Quick Installation Summary

For developers who want to add this agent to Cursor:

1. **Install dependencies**: `./setup_cursor.sh` or `pip install -r requirements.txt`
2. **Configure MCP**: Add server config to `~/Library/Application Support/Cursor/User/globalStorage/mcp.json`
3. **Add command**: Create `.cursor/commands/review-sql.md` in your project
4. **Restart Cursor**: Quit and reopen to load everything
5. **Test**: Type `/review-sql` on any SQL file

See detailed instructions below.

## Quick Start

### 1. Install Dependencies

```bash
cd /path/to/sql-review-agent
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Or use the setup script:

```bash
./setup_cursor.sh
```

### 2. Configure MCP Server in Cursor

**Step 1: Find Cursor's MCP config file:**
- **macOS**: `~/Library/Application Support/Cursor/User/globalStorage/mcp.json`
- **Windows**: `%APPDATA%\Cursor\User\globalStorage\mcp.json`
- **Linux**: `~/.config/Cursor/User/globalStorage/mcp.json`

**Step 2: Get your absolute paths**

Run this command to get the exact configuration for your system:

```bash
./setup_cursor.sh
```

Or manually find your paths:
```bash
# Get the absolute path to your project
pwd

# Get the Python path
which python3  # or: which python
```

**Step 3: Add MCP server configuration**

Open the `mcp.json` file (create it if it doesn't exist) and add the SQL Review Agent configuration:

```json
{
  "mcpServers": {
    "sql-review-agent": {
      "command": "/absolute/path/to/sql-review-agent/venv/bin/python",
      "args": [
        "/absolute/path/to/sql-review-agent/src/server.py"
      ],
      "env": {
        "PYTHONPATH": "/absolute/path/to/sql-review-agent/src",
        "MCP_TRANSPORT": "stdio"
      }
    }
  }
}
```

**Important Notes:**
- Replace `/absolute/path/to/sql-review-agent` with your actual project path
- Use absolute paths (not relative paths)
- The `PYTHONPATH` in the `env` section is **required** for imports to work
- If you have other MCP servers, add this to the existing `mcpServers` object

**Example with multiple MCP servers:**

```json
{
  "mcpServers": {
    "sql-server": {
      "url": "http://localhost:9303/sse",
      "transport": {
        "type": "sse"
      }
    },
    "sql-review-agent": {
      "command": "/Users/yourname/repos/sql-review-agent/venv/bin/python",
      "args": [
        "/Users/yourname/repos/sql-review-agent/src/server.py"
      ],
      "env": {
        "PYTHONPATH": "/Users/yourname/repos/sql-review-agent/src",
        "MCP_TRANSPORT": "stdio"
      }
    }
  }
}
```

**Step 4: Restart Cursor**

Completely quit Cursor (not just close the window) and reopen it to load the MCP server.

### 3. Set Up the `/review-sql` Command

**Step 1: Create the commands directory**

In your project root, create the `.cursor/commands` directory:

```bash
mkdir -p .cursor/commands
```

**Step 2: Create the command file**

The command file is already included in this repository at `.cursor/commands/review-sql.md`. If it doesn't exist in your project, create it with this content:

```markdown
# Review SQL File

Review the currently open SQL file using the SQL Review Agent MCP server. This command uses the `review_sql_file` MCP tool to perform comprehensive validation.

## Action

When this command is executed:
1. Get the currently open file path from the editor
2. Call the `review_sql_file` MCP tool with the file path
3. Parse and display the JSON response with:
   - Score (1-10)
   - Issues categorized as errors, warnings, and recommendations
   - Auto-fixes applied (if any)
   - Summary information

The tool uses:
- Rule-based validation against configured DBA rules
- Execution plan analysis (via SQL Server MCP if available)
- Row count validation for UPDATE/DELETE operations
- Automatic fixing of common issues

## Usage

Type `/review-sql` in the chat to review the currently open SQL file.
```

**Step 3: Restart Cursor**

Restart Cursor to load the new command.

### 4. Test the Setup

**Test 1: Verify MCP Server is Running**

1. Open Cursor
2. Go to **View → Output** (Cmd+Shift+U / Ctrl+Shift+U)
3. Select **"MCP Logs"** from the dropdown
4. Look for messages about `sql-review-agent`:
   - ✅ Should see: "Found 1 tools" or similar
   - ❌ If you see errors, check the configuration

**Test 2: Test the `/review-sql` Command**

1. Create a test SQL file (e.g., `test.sql`):
   ```sql
   SELECT * FROM users;
   ```

2. Open the file in Cursor

3. Type `/review-sql` in the chat and press Enter

4. You should see:
   - The command appears in the command list
   - The AI calls the MCP tool
   - Validation results are displayed

**Test 3: Verify MCP Tool Works**

Ask the AI directly:
```
Use the review_sql_file tool to review test.sql
```

The AI should be able to call the tool and show results.

### 5. Troubleshooting

**Command doesn't appear when typing `/`:**

- Make sure `.cursor/commands/review-sql.md` exists in your project root
- Restart Cursor completely (quit and reopen)
- Check that the file is valid Markdown

**MCP server not starting:**

- Check MCP Logs (View → Output → "MCP Logs")
- Verify all paths in `mcp.json` are absolute
- Ensure `PYTHONPATH` is set in the `env` section
- Test the server manually:
  ```bash
  cd /path/to/sql-review-agent
  source venv/bin/activate
  PYTHONPATH=src python src/server.py
  ```
  (It should start and wait for input - this is normal)

**Tool not found:**

- Verify the MCP server is running (check MCP Logs)
- Check that `mcp.json` has valid JSON syntax
- Ensure the Python virtual environment is activated and dependencies are installed

**Import errors:**

- Make sure `PYTHONPATH` is set correctly in `mcp.json`
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check that the `src` directory contains all required modules

## Usage

### Using the `/review-sql` Command (Recommended)

The easiest way to review SQL files is using the `/review-sql` command:

1. **Open a SQL file** in Cursor
2. **Type `/review-sql`** in the chat
3. **Press Enter** - the command will automatically review the currently open file

**Example:**
```sql
-- src/query.sql
SELECT FirstName, LastName FROM users;
```

Type `/review-sql` → Results show score, issues, and recommendations.

### Review SQL Files via Chat

You can also ask the AI to review files:

```
Review this SQL file: scripts/update_users.sql
```

Or if the file is open:
```
Review this file
```

### Validate Inline SQL

```
Validate this SQL: SELECT * FROM Users WHERE active = 1
```

### Common Prompts

- `/review-sql` - Review the currently open SQL file (command)
- `"Review this SQL file: scripts/update.sql"` - Review a specific file
- `"Check scripts/update.sql for issues"` - Check for issues
- `"Validate this SQL: [your query]"` - Validate inline SQL
- `"What's wrong with this SQL?"` - Get help with SQL issues
- `"Show me the validation rules"` - View configured rules

## Output Format

```json
{
  "score": 7.5,
  "passed": false,
  "issues": {
    "errors": [
      {
        "message": "UPDATE/DELETE would affect 15 rows (max allowed: 10)",
        "explanation": "This operation would modify 15 rows, which exceeds the configured limit of 10 rows.",
        "step": "row_count"
      }
    ],
    "warnings": [
      {
        "message": "Avoid using SELECT * - specify columns explicitly",
        "explanation": "SELECT * can cause performance issues...",
        "step": "rules"
      }
    ],
    "recommendations": []
  },
  "fixed_script": "UPDATE TOP (10) Users SET active = 1 WHERE id > 100",
  "fixes_applied": [
    {
      "issue": "UPDATE/DELETE would affect 15 rows",
      "suggestion": "Added TOP (10) clause to limit affected rows",
      "auto_fixed": true
    }
  ],
  "summary": {
    "total_errors": 1,
    "total_warnings": 1,
    "total_recommendations": 0,
    "steps_completed": 3,
    "steps_passed": 2,
    "file_path": "scripts/update_users.sql"
  }
}
```

### Score Interpretation

- **10.0**: Perfect script, no issues
- **7-9**: Good script with minor warnings/recommendations
- **4-6**: Script has warnings that should be addressed
- **1-3**: Script has errors that must be fixed

## Configuration

### Validation Settings

Edit `config.json`:

```json
{
  "validation": {
    "max_update_delete_rows": 10,
    "enable_execution_plan_check": true,
    "enable_row_count_check": true
  },
  "scoring": {
    "error_penalty": 3,
    "warning_penalty": 1,
    "recommendation_penalty": 0.5
  }
}
```

### Rules Configuration

Rules are defined in `rules/review_rules.json`. Each rule has:

- `id`: Unique identifier
- `name`: Human-readable name
- `enabled`: Whether the rule is active
- `severity`: "error", "warning", or "info"
- `pattern`: Regex pattern to match
- `message`: Short message for violations
- `description`: Detailed explanation

**Reload rules after editing:**
```
Reload the SQL validation rules
```

## SQL Server MCP Integration

For full validation (execution plans + row counts), configure SQL Server MCP alongside this agent.

**How it works:**
1. You ask Cursor to validate SQL with full checks
2. Cursor calls SQL Server MCP's `get_execution_plan()` and `get_query()`
3. Cursor passes results to `validate_sql_script()` or `review_sql_file()`
4. Agent validates everything and returns comprehensive results

**Example:**
```
Review this SQL file with execution plan: scripts/query.sql
```

Cursor automatically orchestrates the MCP calls.

## Running Tests

### Setup Test Environment

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Run All Tests

```bash
pytest tests/ -v
```

### Run Specific Test Categories

```bash
# Unit tests only
pytest tests/unit/ -v

# Integration tests only
pytest tests/integration/ -v

# Specific test file
pytest tests/unit/test_review_engine.py -v

# Specific test
pytest tests/unit/test_review_engine.py::TestSQLReviewEngine::test_review_script_finds_violations -v
```

### Run Tests in Cursor Test Explorer

1. **Select Python Interpreter**: 
   - `Cmd+Shift+P` (macOS) / `Ctrl+Shift+P` (Windows)
   - Type "Python: Select Interpreter"
   - Choose `venv/bin/python`

2. **Open Test Explorer**:
   - Click the test beaker icon in sidebar
   - Or `Cmd+Shift+P` → "Test: Focus on Test View"

3. **Discover Tests**:
   - Tests should auto-discover
   - If not, click "Refresh Tests" or run `pytest` in terminal

4. **Run Tests**:
   - Click play icon next to test
   - Or right-click → "Run Test"

### Test Structure

```
tests/
├── unit/              # Unit tests (fast, no external dependencies)
│   ├── test_review_engine.py
│   ├── test_pipeline.py
│   └── ...
└── integration/       # Integration tests (may require MCP)
    ├── test_mcp_integration.py
    └── test_server_tools.py
```

### Test Coverage

**Total: 49 tests passing**

**Unit Tests (33 tests):**
- `test_review_engine.py` (6) - Initialization, violations, table extraction, rules management
- `test_rules_validation_step.py` (4) - Rule validation, error detection
- `test_execution_plan_validation_step.py` (6) - Table scans, missing indexes, expensive operations
- `test_row_count_validation_step.py` (7) - Row count limits, UPDATE/DELETE validation
- `test_pipeline.py` (6) - Pipeline orchestration, scoring, issue categorization
- `test_script_fixer.py` (4) - Auto-fixing logic, fix tracking

**Integration Tests (10 tests, 3 skipped by default):**
- `test_mcp_integration.py` (6) - Real execution plans, row counts, full pipeline
- `test_server_tools.py` (4) - MCP tool integration, server functionality
- `test_file_review.py` (3) - File-based review functionality

**Test Markers:**
- `@pytest.mark.unit` - Unit tests (mocked dependencies)
- `@pytest.mark.integration` - Integration tests (real MCP)
- `@pytest.mark.skip` - Skipped tests (require MCP setup)

**Filtering Tests:**
```bash
# Only unit tests
pytest -m unit

# Only integration tests  
pytest -m integration

# Skip integration tests
pytest -m "not integration"

# Run with coverage
pytest --cov=src --cov-report=html
```

**Mocking in Unit Tests:**

Unit tests mock MCP functions. Example:

```python
async def mock_get_execution_plan(query, db):
    return {
        "success": True,
        "plan": "<ShowPlanXML>...</ShowPlanXML>"
    }

step = ExecutionPlanValidationStep(mock_get_execution_plan)
result = await step.validate(sql, database="TestDB")
```

**Writing New Tests:**

```python
# Unit test example
@pytest.mark.asyncio
async def test_my_validation_step():
    step = MyValidationStep()
    result = await step.validate("SELECT * FROM Users")
    assert result.passed == False

# Integration test example
@pytest.mark.integration
@pytest.mark.asyncio
async def test_with_real_mcp():
    # Use actual MCP tools when available
    result = await get_execution_plan("SELECT * FROM Users", "mcpay")
    assert result["success"] == True
```

## Adding New Validation Steps

### Step 1: Create Validation Step Class

Create `src/validators/my_validation_step.py`:

```python
from typing import Dict, Any, Optional
from .base import ValidationStep, ValidationResult, ValidationIssue

class MyCustomValidationStep(ValidationStep):
    """Validates something specific about SQL scripts"""
    
    def __init__(self, optional_param=None):
        """Initialize with optional parameters"""
        self.optional_param = optional_param
    
    async def validate(
        self,
        sql_script: str,
        database: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> ValidationResult:
        """Implement your validation logic"""
        issues = []
        
        # Your validation logic
        if "BAD_PATTERN" in sql_script:
            issues.append(ValidationIssue(
                step="my_custom_step",
                severity="warning",  # "error", "warning", or "info"
                message="Short message describing the issue",
                explanation="Detailed explanation of why this is an issue",
                fix_suggestion="How to fix it"
            ))
        
        return ValidationResult(
            step="my_custom_step",
            passed=len([i for i in issues if i.severity == "error"]) == 0,
            issues=issues
        )
```

### Step 2: Add to Pipeline

In `src/server.py`:

```python
from validators.my_validation_step import MyCustomValidationStep

# In validate_sql_script or review_sql_file function:
pipeline = ValidationPipeline(config)
pipeline.add_step(RulesValidationStep(review_engine))
pipeline.add_step(MyCustomValidationStep(optional_param="value"))
```

### Step 3: (Optional) Add Configuration

Add to `config.json`:

```json
{
  "validation": {
    "enable_my_custom_check": true,
    "my_custom_threshold": 100
  }
}
```

Use in your step:

```python
def __init__(self, config: Dict[str, Any]):
    self.enabled = config.get('validation', {}).get('enable_my_custom_check', True)
    self.threshold = config.get('validation', {}).get('my_custom_threshold', 100)
```

### Step 4: (Optional) Add Auto-Fixing

In `src/script_fixer.py`:

```python
def _fix_my_custom_issue(self, sql_script: str, issue: Dict[str, Any]) -> str:
    if 'bad pattern' in issue.get('message', '').lower():
        fixed = sql_script.replace("BAD_PATTERN", "GOOD_PATTERN")
        self.fixes_applied.append({
            "issue": issue.get('message'),
            "suggestion": "Fixed the pattern",
            "auto_fixed": True
        })
        return fixed
    return sql_script

# In fix_script method:
if step == "my_custom_step":
    fixed_script = self._fix_my_custom_issue(fixed_script, issue)
```

**Best Practices:**
- Always return a `ValidationResult`, even if validation is skipped
- Use appropriate severity levels: `"error"` (must fix), `"warning"` (should fix), `"info"` (recommendation)
- Provide helpful explanations and fix suggestions
- Handle missing data gracefully (skip validation rather than failing)

See `src/validators/validation_step_template.py` for a complete template.

## Available Tools

The agent exposes these MCP tools:

- `review_sql_file` - **Review SQL files from workspace** (Recommended)
- `validate_sql_script` - Validate inline SQL
- `get_review_rules` - Get current validation rules
- `reload_rules` - Reload rules from file
- `extract_sql_metadata` - Extract tables/columns from SQL

## Troubleshooting

### `/review-sql` Command Not Appearing

**Problem:** The `/review-sql` command doesn't show up when you type `/` in Cursor.

**Solutions:**
1. **Verify the command file exists:**
   ```bash
   ls -la .cursor/commands/review-sql.md
   ```
   The file should exist in your project root.

2. **Check file location:**
   - The file must be at: `.cursor/commands/review-sql.md` (relative to project root)
   - Not in a subdirectory or parent directory

3. **Verify file content:**
   - Make sure the file contains valid Markdown
   - Check that it has the `# Review SQL File` header

4. **Restart Cursor:**
   - Completely quit Cursor (Cmd+Q / Ctrl+Q)
   - Reopen Cursor
   - Wait a few seconds for commands to load

5. **Check Cursor version:**
   - Make sure you're using a recent version of Cursor
   - Commands feature may not be available in older versions

### Tools Not Appearing in Cursor (MCP Tools Not Found)

**Common causes and fixes:**

1. **Missing PYTHONPATH in MCP config** (Most Common)
   
   Your MCP config must include `PYTHONPATH` in the `env` section:
   
   ```json
   {
     "mcpServers": {
       "sql-review-agent": {
         "command": "/absolute/path/to/sql-review-agent/venv/bin/python",
         "args": [
           "/absolute/path/to/sql-review-agent/src/server.py"
         ],
         "cwd": "/absolute/path/to/sql-review-agent",
         "env": {
           "PYTHONPATH": "/absolute/path/to/sql-review-agent/src"
         }
       }
     }
   }
   ```
   
   **Important:** Replace `/absolute/path/to/sql-review-agent` with your actual path!

2. **Test if server can start:**
   
   ```bash
   cd /path/to/sql-review-agent
   source venv/bin/activate
   python src/server.py
   ```
   
   If you see errors, fix them first. The server should start and wait for input (it uses stdio).

3. **Check Cursor's MCP logs:**
   
   - Open Cursor's Developer Tools: `Cmd+Shift+P` → "Developer: Toggle Developer Tools"
   - Check the Console tab for MCP errors
   - Look for messages about "sql-review-agent" server

4. **Verify MCP config file location:**
   
   - **macOS**: `~/Library/Application Support/Cursor/User/globalStorage/mcp.json`
   - **Windows**: `%APPDATA%\Cursor\User\globalStorage\mcp.json`
   - **Linux**: `~/.config/Cursor/User/globalStorage/mcp.json`
   
   Make sure the file exists and has valid JSON.

5. **Restart Cursor completely:**
   
   - Quit Cursor completely (not just close window)
   - Reopen Cursor
   - Wait a few seconds for MCP servers to initialize

6. **Verify Python path:**
   
   ```bash
   # Test if imports work
   cd /path/to/sql-review-agent
   source venv/bin/activate
   PYTHONPATH=src python -c "from review_engine import SQLReviewEngine; print('OK')"
   ```

### Agent Not Appearing in Cursor

1. **Check paths**: Ensure all paths in `mcp.json` are absolute
2. **Check virtual environment**: Make sure dependencies are installed
3. **Check logs**: Look for errors in Cursor's MCP logs
4. **Restart Cursor**: MCP servers load on startup

### File Not Found

- Use relative path from workspace root: `scripts/update.sql`
- Or use absolute path: `/full/path/to/file.sql`
- Check file exists and is readable

### Tests Not Running

1. **Activate virtual environment**: `source venv/bin/activate`
2. **Install dependencies**: `pip install -r requirements.txt`
3. **Select correct interpreter**: Use `venv/bin/python` in Cursor
4. **Check pytest.ini**: Ensure test paths are configured

### SQL Server MCP Integration Not Working

1. **Verify SQL Server MCP is configured**: Should appear in MCP servers list
2. **Check database access**: Ensure you can connect to the database
3. **Test MCP tools directly**: Try calling SQL Server MCP tools manually

## Development Workflow

### Example: Writing and Reviewing SQL

```bash
# 1. Create SQL file
vim scripts/update_users.sql

# 2. Write SQL
UPDATE Users SET active = 1 WHERE id > 100

# 3. In Cursor, ask:
"Review this SQL file: scripts/update_users.sql"

# 4. Review results
# - Check score (aim for 8+)
# - Fix errors
# - Consider warnings

# 5. Re-validate
"Review this SQL file again: scripts/update_users.sql"

# 6. When satisfied, commit
git add scripts/update_users.sql
git commit -m "Update user status"
```

### Best Practices

1. **Review early and often** - Don't wait until the end
2. **Use relative paths** - Easier to share and maintain
3. **Organize files** - Use clear directory structure
4. **Review before commit** - Catch issues early
5. **Customize rules** - Add project-specific rules
6. **Track scores** - Monitor validation scores over time

## Project Structure

```
sql-review-agent/
├── src/
│   ├── server.py              # MCP server and tools
│   ├── review_engine.py        # Rule-based validation engine
│   ├── script_fixer.py         # Auto-fixing logic
│   └── validators/
│       ├── base.py             # Base classes
│       ├── pipeline.py         # Validation pipeline
│       ├── rules_validation_step.py
│       ├── execution_plan_validation_step.py
│       ├── row_count_validation_step.py
│       └── validation_step_template.py
├── rules/
│   └── review_rules.json       # DBA-defined rules
├── config.json                 # Configuration
├── tests/                      # Test suite
├── examples/                    # Example SQL files
└── README.md                   # This file
```

## License

[Add your license here]

## Contributing

[Add contributing guidelines here]
