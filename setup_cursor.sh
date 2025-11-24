#!/bin/bash
# Setup script for Cursor MCP integration

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$SCRIPT_DIR"

echo "🚀 Setting up SQL Review Agent for Cursor..."

# Check if virtual environment exists
if [ ! -d "$PROJECT_ROOT/venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv "$PROJECT_ROOT/venv"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source "$PROJECT_ROOT/venv/bin/activate"

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r "$PROJECT_ROOT/requirements.txt" > /dev/null 2>&1

echo ""
echo "✅ Installation complete!"
echo ""
echo "📝 Next steps:"
echo ""
echo "1. Add this to your Cursor MCP configuration:"
echo ""
echo "   Location:"
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "   ~/Library/Application Support/Cursor/User/globalStorage/mcp.json"
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    echo "   %APPDATA%\\Cursor\\User\\globalStorage\\mcp.json"
else
    echo "   ~/.config/Cursor/User/globalStorage/mcp.json"
fi
echo ""
echo "   Configuration:"
echo "   {"
echo "     \"mcpServers\": {"
echo "       \"sql-review-agent\": {"
echo "         \"command\": \"$PROJECT_ROOT/venv/bin/python\","
echo "         \"args\": ["
echo "           \"$PROJECT_ROOT/src/server.py\""
echo "         ],"
echo "         \"cwd\": \"$PROJECT_ROOT\","
echo "         \"env\": {"
echo "           \"PYTHONPATH\": \"$PROJECT_ROOT/src\""
echo "         }"
echo "       }"
echo "     }"
echo "   }"
echo ""
echo "2. Restart Cursor"
echo ""
echo "3. Test it by asking: \"Validate this SQL: SELECT * FROM Users\""
echo ""
echo "📚 For detailed instructions, see CURSOR_INTEGRATION.md"


