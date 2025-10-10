#!/bin/bash

# Code Formatting Script for Cappy Intelligence Layer
# This script formats all Python code according to project standards

echo "🎨 Cappy Code Formatter"
echo "======================="
echo ""

# Check if we're in the right directory
if [ ! -d "intelligence-layer" ]; then
    echo "❌ Error: intelligence-layer directory not found!"
    echo "Please run this script from the project root directory."
    exit 1
fi

# Check if formatting tools are installed
echo "📋 Checking formatting tools..."

if ! command -v black &> /dev/null; then
    echo "Installing black..."
    pip install black
fi

if ! command -v isort &> /dev/null; then
    echo "Installing isort..."
    pip install isort
fi

echo "✅ Formatting tools ready!"
echo ""

# Format with Black
echo "🎨 Formatting code with Black..."
black intelligence-layer/

# Sort imports with isort
echo "📚 Sorting imports with isort..."
isort intelligence-layer/

# Optional: Run flake8 check
if command -v flake8 &> /dev/null; then
    echo ""
    echo "🔍 Running linting check..."
    flake8 intelligence-layer/ --max-line-length=100 --exclude=__pycache__,*.pyc --statistics || true
fi

echo ""
echo "🎉 Code formatting complete!"
echo ""
echo "📝 Next steps:"
echo "1. Review the changes: git diff"
echo "2. Commit the changes: git add -A && git commit -m '🎨 Format code with Black and isort'"
echo "3. Push to repository: git push"
echo ""
echo "💡 Tip: You can also run these commands individually:"
echo "   - black intelligence-layer/     # Format code"
echo "   - isort intelligence-layer/     # Sort imports"
echo "   - flake8 intelligence-layer/    # Check linting"