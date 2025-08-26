#!/bin/bash
# Start Python LSP Server for testing_folder project

echo "🚀 Starting Python Language Server for testing_folder"
echo "=" * 50

# Activate virtual environment
if [ -d ".venv" ]; then
    echo "📦 Activating virtual environment..."
    source .venv/bin/activate
else
    echo "❌ Virtual environment not found. Run setup_lsp.sh first."
    exit 1
fi

# Check if pylsp is installed
if ! command -v pylsp &> /dev/null; then
    echo "❌ pylsp not found. Installing..."
    uv pip install "python-lsp-server[all]" python-lsp-ruff python-lsp-black
fi

echo "✅ Python LSP Server ready!"
echo ""
echo "Available commands:"
echo "  # Start LSP server (stdio mode for editors)"
echo "  pylsp"
echo ""
echo "  # Start LSP server on TCP (for testing)"
echo "  pylsp --tcp --host 127.0.0.1 --port 2087"
echo ""
echo "  # Start with verbose logging"
echo "  pylsp -v"
echo ""

# Default action - start in stdio mode
if [ "$1" == "--start" ]; then
    echo "🔌 Starting LSP server in stdio mode..."
    exec pylsp
elif [ "$1" == "--tcp" ]; then
    echo "🌐 Starting LSP server on TCP port 2087..."
    exec pylsp --tcp --host 127.0.0.1 --port 2087
else
    echo "💡 Usage:"
    echo "  ./start_lsp.sh --start    # Start in stdio mode"
    echo "  ./start_lsp.sh --tcp     # Start on TCP port 2087"
    echo "  ./start_lsp.sh           # Show this help"
fi