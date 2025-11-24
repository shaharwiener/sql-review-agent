#!/bin/bash
# Setup script for running tests

echo "Setting up test environment..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "Setup complete! To run tests:"
echo "  source venv/bin/activate"
echo "  pytest tests/unit/ -v"
echo ""
echo "Or use Cursor's test runner after activating the virtual environment."














