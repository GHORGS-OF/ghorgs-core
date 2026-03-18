#!/usr/bin/env bash
#
# Quick start script for ghorgs-core development
#
# This script sets up the development environment and runs basic checks.
#

set -e  # Exit on error

echo "🚀 GHORGS-Core Quick Start"
echo "=========================="
echo ""

# Check if Poetry is installed
if ! command -v poetry &> /dev/null; then
    echo "❌ Poetry is not installed."
    echo "   Install it with: curl -sSL https://install.python-poetry.org | python3 -"
    exit 1
fi

echo "✅ Poetry found: $(poetry --version)"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
poetry install
echo "✅ Dependencies installed"
echo ""

# Create config directory if it doesn't exist
mkdir -p config data

# Copy example config if config doesn't exist
if [ ! -f "config/orgs.yaml" ]; then
    echo "📝 Creating sample configuration..."
    cp config/orgs.yaml.example config/orgs.yaml
    echo "✅ Configuration created at config/orgs.yaml"
    echo "   Edit this file with your GitHub organization details."
    echo ""
fi

# Run tests
echo "🧪 Running tests..."
poetry run pytest -v
echo "✅ Tests passed"
echo ""

# Check code formatting
echo "🎨 Checking code formatting..."
poetry run black --check src tests || {
    echo "⚠️  Code formatting issues found. Run 'make format' to fix."
}
echo ""

# Run linters
echo "🔍 Running linters..."
poetry run ruff check src tests || {
    echo "⚠️  Linting issues found. Run 'make lint' for details."
}
echo ""

# Type checking
echo "🔎 Running type checker..."
poetry run mypy src || {
    echo "⚠️  Type checking issues found."
}
echo ""

echo "✨ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit config/orgs.yaml with your GitHub organization(s)"
echo "  2. Set environment variables for GitHub tokens:"
echo "     export GITHUB_TOKEN_MY_ORG='ghp_yourTokenHere'"
echo "  3. Run the development server:"
echo "     make dev"
echo "  4. Visit http://localhost:8000/docs for API documentation"
echo ""
echo "Useful commands:"
echo "  make test       - Run tests with coverage"
echo "  make format     - Format code"
echo "  make lint       - Run linters"
echo "  make dev        - Run dev server with auto-reload"
echo "  make help       - Show all available commands"
echo ""
