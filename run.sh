#!/bin/bash
# letsgetit - Shell Runner for Termux/Linux
# Usage: bash run.sh

set -e

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python not found. Install with: pkg install python"
    exit 1
fi

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check if requirements are installed
echo "🔍 Checking dependencies..."
python3 -c "import requests, colorama" 2>/dev/null || {
    echo "📦 Installing dependencies..."
    python3 -m pip install -q -r "$SCRIPT_DIR/requirements.txt"
}

echo "✅ Dependencies ready"
echo ""
echo "🚀 Starting letsgetit..."
echo ""

# Run the main tool
python3 "$SCRIPT_DIR/letsgetit.py"
