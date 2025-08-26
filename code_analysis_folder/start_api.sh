#!/bin/bash
# Start LSP API Server with Swagger documentation

echo "🚀 Starting LSP API Server with Swagger"
echo "=" * 50

# Activate virtual environment
if [ -d ".venv" ]; then
    echo "📦 Activating virtual environment..."
    source .venv/bin/activate
else
    echo "❌ Virtual environment not found. Run setup first."
    exit 1
fi

# Check if FastAPI is installed
if ! python3 -c "import fastapi" &> /dev/null; then
    echo "📦 Installing FastAPI..."
    uv pip install fastapi uvicorn
fi

# Set default values
HOST=${1:-"0.0.0.0"}
PORT=${2:-"8000"}

echo "📡 Starting API server..."
echo "🌐 API URL: http://${HOST}:${PORT}"
echo "📚 Swagger docs: http://${HOST}:${PORT}/docs"
echo "📖 ReDoc: http://${HOST}:${PORT}/redoc"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the server
python3 lsp_api.py --host $HOST --port $PORT --reload