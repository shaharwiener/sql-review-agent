# SQL Review Agent - Cursor Integration Diagnostics

## Current Status

✅ **Server Code**: All 7 tools are correctly registered
✅ **Configuration**: `mcp.json` is valid JSON
❌ **Cursor Discovery**: Cursor only shows 4 tools (from sql-server), not the 7 from sql-review-agent

## Verification Steps

### 1. Check Server Starts Correctly

```bash
cd /Users/shahar.wiener/repos/sql-review-agent
export PYTHONPATH="/Users/shahar.wiener/repos/sql-review-agent/src"
export MCP_TRANSPORT="stdio"
/Users/shahar.wiener/repos/sql-review-agent/venv/bin/python \
    /Users/shahar.wiener/repos/sql-review-agent/src/server.py
```

You should see:
- "✅ SQL Review Agent MCP server starting..."
- "✅ Registered 7 tools"
- Server will hang (waiting for JSON-RPC) - this is **expected**

Press Ctrl+C to stop.

### 2. Check MCP Configuration

**Global config** (Cursor's default):
```bash
cat ~/Library/Application\ Support/Cursor/User/globalStorage/mcp.json
```

**Project config** (backup, if global doesn't work):
```bash
cat .cursor/mcp.json
```

Both should contain the `sql-review-agent` configuration.

### 3. Check Cursor's MCP Logs

1. Open Cursor
2. View → Output (Cmd+Shift+U)
3. Select "MCP Logs" from dropdown
4. Look for:
   - Any errors mentioning "sql-review-agent"
   - Server startup messages
   - Connection failures

### 4. Verify Tools Are Registered

```bash
cd /Users/shahar.wiener/repos/sql-review-agent
/Users/shahar.wiener/repos/sql-review-agent/venv/bin/python -c "
import sys
sys.path.insert(0, 'src')
import server
if hasattr(server.mcp, '_tool_manager'):
    tools = server.mcp._tool_manager._tools
    print(f'✅ {len(tools)} tools registered:')
    for name in sorted(tools.keys()):
        print(f'   - {name}')
"
```

Should show 7 tools:
- extract_sql_metadata
- get_review_rules
- reload_rules
- review_sql_file
- review_sql_script
- review_sql_script_with_schema
- validate_sql_script

## Troubleshooting

### If Cursor Still Doesn't Show Tools

1. **Completely quit Cursor** (Cmd+Q, not just close window)
2. **Restart Cursor**
3. **Check MCP Logs** for any error messages
4. **Verify Python path** - Make sure `/Users/shahar.wiener/repos/sql-review-agent/venv/bin/python` exists and is executable
5. **Check file permissions** - Make sure `src/server.py` is readable

### Common Issues

- **"Command not found"**: Python path in `mcp.json` is incorrect
- **"Module not found"**: `PYTHONPATH` not set correctly in `mcp.json`
- **Server crashes silently**: Check MCP Logs for error messages
- **Tools not appearing**: Server may not be starting - check MCP Logs

## Next Steps

If the server starts correctly but Cursor still doesn't show the tools:

1. Check Cursor's Developer Tools (Cmd+Shift+P → "Developer: Toggle Developer Tools")
2. Look in Console tab for MCP-related errors
3. Try restarting Cursor completely
4. Verify the `mcp.json` location matches Cursor's expectations




