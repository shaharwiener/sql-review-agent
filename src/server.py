"""
SQL Review Agent MCP Server
Comprehensive SQL script validation using DBA-defined rules and SQL Server MCP.

This agent uses a validation pipeline that:
1. Validates against configured rules
2. Checks execution plans for performance issues
3. Validates row counts for UPDATE/DELETE operations
4. Provides scoring (1-10), detailed issues, and auto-fixes
"""
import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional, Callable

# Set PYTHONPATH before any local imports
# This ensures imports work even if PYTHONPATH isn't set in environment
_script_dir = Path(__file__).parent
if str(_script_dir) not in sys.path:
    sys.path.insert(0, str(_script_dir))

from mcp.server.fastmcp import FastMCP

# Helper to run async code from sync functions
def run_async(coro):
    """Run async coroutine from sync context"""
    try:
        # Try to get existing event loop
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If loop is running, we need nest_asyncio
            try:
                import nest_asyncio
                nest_asyncio.apply()
                return loop.run_until_complete(coro)
            except (ImportError, RuntimeError):
                # Fallback: create new event loop in thread
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, coro)
                    return future.result()
        else:
            return loop.run_until_complete(coro)
    except RuntimeError:
        # No event loop, create one
        return asyncio.run(coro)

# Debug logging to stderr (Cursor captures this)
def safe_log(msg: str):
    """Log a debug message as JSON to stderr"""
    print(json.dumps({"type": "debug", "message": msg}), file=sys.stderr, flush=True)

# Import components
from review_engine import SQLReviewEngine
from validators import ValidationPipeline
from validators.rules_validation_step import RulesValidationStep
from validators.execution_plan_validation_step import ExecutionPlanValidationStep
from validators.row_count_validation_step import RowCountValidationStep
from script_fixer import ScriptFixer

# Initialize the MCP server
mcp = FastMCP("sql-review-agent")
safe_log("🚀 SQL Review Agent MCP server initializing...")

# Initialize components with error handling
script_dir = Path(__file__).parent
rules_file = script_dir.parent / "rules" / "review_rules.json"
config_file = script_dir.parent / "config.json"

try:
    review_engine = SQLReviewEngine(rules_file)
    safe_log(f"✅ Loaded {len(review_engine.rules)} review rules")
except Exception as e:
    safe_log(f"⚠️  Error loading review engine: {e}")
    import traceback
    safe_log(f"Traceback: {traceback.format_exc()}")
    # Re-raise to fail fast - we need review_engine to work
    raise

try:
    script_fixer = ScriptFixer()
except Exception as e:
    safe_log(f"⚠️  Error initializing script fixer: {e}")
    import traceback
    safe_log(f"Traceback: {traceback.format_exc()}")
    # Re-raise to fail fast - we need script_fixer to work
    raise

# Load configuration
config = {}
try:
    if config_file.exists():
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
    else:
        # Default config
        config = {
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
except Exception as e:
    safe_log(f"⚠️  Error loading config: {e}, using defaults")
    config = {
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

safe_log("✅ SQL Review Agent MCP server initialized successfully")


@mcp.tool()
def review_sql_file(file_path: str) -> str:
    """
    Review the SQL script in the currently open file.
    
    This tool validates SQL scripts against configured rules, checks for performance issues,
    and provides auto-fixes. Perfect for reviewing SQL files as you work on them.
    
    Args:
        file_path: Path to the SQL file (relative to workspace root or absolute path)
    
    Returns:
        JSON string containing validation results with score, issues, and fixed script
    """
    try:
        # Resolve file path
        file_path_obj = Path(file_path)
        
        # If relative path, try to resolve from workspace root
        if not file_path_obj.is_absolute():
            # Try to find workspace root (parent of src directory)
            workspace_root = script_dir.parent
            file_path_obj = workspace_root / file_path
        else:
            file_path_obj = Path(file_path)
        
        # Check if file exists
        if not file_path_obj.exists():
            return json.dumps({
                "score": 1,
                "passed": False,
                "error": f"File not found: {file_path}",
                "issues": {
                    "errors": [{
                        "message": f"SQL file not found: {file_path}",
                        "explanation": "The specified file path does not exist. Check the path and try again.",
                        "step": "file_reading"
                    }],
                    "warnings": [],
                    "recommendations": []
                },
                "fixed_script": None,
                "summary": {
                    "file_path": str(file_path_obj),
                    "file_found": False
                }
            }, indent=2)
        
        # Read file content
        try:
            with open(file_path_obj, 'r', encoding='utf-8') as f:
                sql_script = f.read()
        except UnicodeDecodeError:
            return json.dumps({
                "score": 1,
                "passed": False,
                "error": f"File is not valid UTF-8 text: {file_path}",
                "issues": {
                    "errors": [{
                        "message": f"File encoding error: {file_path}",
                        "explanation": "The file could not be read as UTF-8 text. Ensure it's a text file.",
                        "step": "file_reading"
                    }],
                    "warnings": [],
                    "recommendations": []
                },
                "fixed_script": None,
                "summary": {
                    "file_path": str(file_path_obj),
                    "file_found": True,
                    "readable": False
                }
            }, indent=2)
        
        if not sql_script.strip():
            return json.dumps({
                "score": 10,
                "passed": True,
                "issues": {
                    "errors": [],
                    "warnings": [{
                        "message": "File is empty",
                        "explanation": "The SQL file contains no content.",
                        "step": "file_reading"
                    }],
                    "recommendations": []
                },
                "fixed_script": None,
                "summary": {
                    "file_path": str(file_path_obj),
                    "file_found": True,
                    "readable": True,
                    "empty": True
                }
            }, indent=2)
        
        # Use the existing validate_sql_script logic
        # Create validation pipeline
        pipeline = ValidationPipeline(config)
        
        # Add rules validation step
        pipeline.add_step(RulesValidationStep(review_engine))
        
        # Prepare validation context
        validation_context = {}
        
        # Run validation pipeline (async from sync)
        validation_result = run_async(pipeline.validate(
            sql_script=sql_script,
            database=None,
            context=validation_context
        ))
        
        # Attempt to fix issues
        all_issues = (
            validation_result['issues']['errors'] +
            validation_result['issues']['warnings'] +
            validation_result['issues']['recommendations']
        )
        
        fix_result = script_fixer.fix_script(sql_script, all_issues)
        
        # Format response
        response = {
            "score": round(validation_result['score'], 1),
            "passed": validation_result['passed'],
            "issues": {
                "errors": [
                    {
                        "message": i['message'],
                        "explanation": i['explanation'],
                        "step": i['step']
                    }
                    for i in validation_result['issues']['errors']
                ],
                "warnings": [
                    {
                        "message": i['message'],
                        "explanation": i['explanation'],
                        "step": i['step']
                    }
                    for i in validation_result['issues']['warnings']
                ],
                "recommendations": [
                    {
                        "message": i['message'],
                        "explanation": i['explanation'],
                        "step": i['step']
                    }
                    for i in validation_result['issues']['recommendations']
                ]
            },
            "fixed_script": fix_result['fixed_script'] if fix_result['fixes_count'] > 0 else None,
            "fixes_applied": fix_result['fixes_applied'],
            "summary": {
                **validation_result['summary'],
                "file_path": str(file_path_obj),
                "file_found": True,
                "readable": True
            }
        }
        
        return json.dumps(response, indent=2)
    
    except Exception as e:
        return json.dumps({
            "score": 1,
            "passed": False,
            "error": str(e),
            "issues": {
                "errors": [{"message": f"Error reviewing file: {str(e)}", "explanation": "An error occurred while reviewing the SQL file."}],
                "warnings": [],
                "recommendations": []
            },
            "fixed_script": None,
            "fixes_applied": []
        }, indent=2)


if __name__ == "__main__":
    # Log startup info immediately (before any potential errors)
    try:
        safe_log("✅ SQL Review Agent MCP server starting...")
        safe_log(f"📦 Python: {sys.executable}")
        safe_log(f"📦 PYTHONPATH: {os.environ.get('PYTHONPATH', 'not set')}")
        safe_log(f"📦 Working directory: {os.getcwd()}")
        safe_log(f"📦 Script path: {__file__}")
        
        # Verify tools are registered
        if hasattr(mcp, '_tool_manager') and hasattr(mcp._tool_manager, '_tools'):
            tool_count = len(mcp._tool_manager._tools)
            safe_log(f"✅ Registered {tool_count} tools")
            tool_names = list(mcp._tool_manager._tools.keys())[:3]
            safe_log(f"   Tools: {', '.join(tool_names)}{'...' if tool_count > 3 else ''}")
        else:
            safe_log("⚠️  Warning: Could not verify tool registration")
        
        # Read transport from environment (defaults to stdio for Cursor)
        transport = os.getenv("MCP_TRANSPORT", "stdio")
        safe_log(f"🚀 Starting SQL Review Agent MCP server in '{transport}' mode")
        
        # Run the server
        mcp.run(transport=transport)
    except KeyboardInterrupt:
        safe_log("⚠️  Server interrupted by user")
        sys.exit(0)
    except Exception as e:
        safe_log(f"❌ Fatal error running server: {str(e)}")
        import traceback
        safe_log(f"❌ Traceback:\n{traceback.format_exc()}")
        # Also print to stderr in case safe_log doesn't work
        print(f"FATAL ERROR: {e}", file=sys.stderr, flush=True)
        traceback.print_exc(file=sys.stderr)
        sys.exit(1)



