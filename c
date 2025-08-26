#!/bin/zsh
# Claude Code launcher script - can be executed directly

# Check if venv exists in current directory and activate it
if [[ -d "venv" ]]; then
    echo "Activating Python virtual environment from $(pwd)..."
    source venv/bin/activate
else
    echo "No virtual environment found in $(pwd), skipping activation..."
fi

# Install/update Claude Code
echo "Installing/updating Claude Code..."
# Try without sudo first, fallback to sudo if needed
npm install -g @anthropic-ai/claude-code 2>/dev/null || sudo npm install -g @anthropic-ai/claude-code

# Check if Claude Code is available
if ! command -v claude &> /dev/null; then
    echo "❌ Failed to install Claude Code. Please try manually:"
    echo "   sudo npm install -g @anthropic-ai/claude-code"
    echo "   # OR"
    echo "   claude doctor  # for diagnostics"
    exit 1
fi

echo "Starting Claude Code..."
claude --dangerously-skip-permissions
