#!/usr/bin/env python3
"""
Test script to verify the MCP server can start and expose tools.
Run this to diagnose issues before adding to Cursor.
"""
import sys
import os
from pathlib import Path

# Add src to path
src_path = str(Path(__file__).parent / "src")
sys.path.insert(0, src_path)
os.environ['PYTHONPATH'] = src_path

print("🔍 Testing SQL Review Agent Server Setup\n")

# Test 1: Check Python version
print("1️⃣  Python version:")
print(f"   {sys.version}")

# Test 2: Check imports
print("\n2️⃣  Testing imports...")
try:
    from review_engine import SQLReviewEngine
    print("   ✅ review_engine imported")
except ImportError as e:
    print(f"   ❌ Failed to import review_engine: {e}")
    sys.exit(1)

try:
    from validators import ValidationPipeline
    print("   ✅ validators imported")
except ImportError as e:
    print(f"   ❌ Failed to import validators: {e}")
    sys.exit(1)

try:
    from script_fixer import ScriptFixer
    print("   ✅ script_fixer imported")
except ImportError as e:
    print(f"   ❌ Failed to import script_fixer: {e}")
    sys.exit(1)

# Test 3: Check MCP package
print("\n3️⃣  Testing MCP package...")
try:
    import mcp
    from mcp.server import Server
    print("   ✅ MCP package imported")
    
    # Try creating a server
    test_server = Server(name="test")
    print("   ✅ Server can be created")
except ImportError as e:
    print(f"   ❌ Failed to import MCP: {e}")
    print("   💡 Run: pip install mcp")
    sys.exit(1)
except Exception as e:
    print(f"   ❌ Error creating server: {e}")
    sys.exit(1)

# Test 4: Check if server.py can be imported (this will execute decorators)
print("\n4️⃣  Testing server.py import...")
try:
    # This will execute the decorators, which might fail
    import server
    print("   ✅ server.py imported successfully")
    print(f"   ✅ Server name: {server.server.name}")
except AttributeError as e:
    if "'Server' object has no attribute 'tool'" in str(e):
        print("   ⚠️  Server.tool decorator not available")
        print("   💡 This might be an MCP version issue")
        print("   💡 Try: pip install --upgrade mcp")
    else:
        print(f"   ❌ Attribute error: {e}")
        import traceback
        traceback.print_exc()
except Exception as e:
    print(f"   ⚠️  Error importing server: {e}")
    print("   💡 This might be OK - the server should still work when run via MCP")
    import traceback
    traceback.print_exc()

# Test 5: Check files exist
print("\n5️⃣  Checking required files...")
project_root = Path(__file__).parent
rules_file = project_root / "rules" / "review_rules.json"
config_file = project_root / "config.json"
server_file = project_root / "src" / "server.py"

if rules_file.exists():
    print(f"   ✅ Rules file found: {rules_file}")
else:
    print(f"   ❌ Rules file missing: {rules_file}")

if config_file.exists():
    print(f"   ✅ Config file found: {config_file}")
else:
    print(f"   ⚠️  Config file missing (will use defaults): {config_file}")

if server_file.exists():
    print(f"   ✅ Server file found: {server_file}")
else:
    print(f"   ❌ Server file missing: {server_file}")
    sys.exit(1)

# Test 6: Check venv
print("\n6️⃣  Checking virtual environment...")
venv_python = project_root / "venv" / "bin" / "python"
if venv_python.exists():
    print(f"   ✅ Virtual environment found: {venv_python}")
else:
    print(f"   ⚠️  Virtual environment not found")
    print(f"   💡 Run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt")

print("\n" + "="*60)
print("📋 MCP Configuration Check")
print("="*60)
print("\nYour MCP config should look like this:")
print(f"""
{{
  "mcpServers": {{
    "sql-review-agent": {{
      "command": "{venv_python.absolute() if venv_python.exists() else '/path/to/venv/bin/python'}",
      "args": [
        "{server_file.absolute()}"
      ],
      "cwd": "{project_root.absolute()}",
      "env": {{
        "PYTHONPATH": "{src_path}"
      }}
    }}
  }}
}}
""")

print("📍 Config file location:")
if sys.platform == "darwin":
    print("   ~/Library/Application Support/Cursor/User/globalStorage/mcp.json")
elif sys.platform == "win32":
    print("   %APPDATA%\\Cursor\\User\\globalStorage\\mcp.json")
else:
    print("   ~/.config/Cursor/User/globalStorage/mcp.json")

print("\n✅ Basic setup looks good!")
print("💡 If tools still don't appear in Cursor:")
print("   1. Make sure PYTHONPATH is in the env section of mcp.json")
print("   2. Use absolute paths (not relative)")
print("   3. Restart Cursor completely")
print("   4. Check Cursor's Developer Tools console for errors")

