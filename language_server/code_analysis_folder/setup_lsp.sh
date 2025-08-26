#!/bin/bash
# Setup Python LSP for testing_folder project

echo "🔧 Setting up Python Language Server for testing_folder"

# Install python-lsp-server with all plugins
echo "📦 Installing python-lsp-server..."
python3 -m pip install "python-lsp-server[all]"

# Additional useful plugins
echo "📦 Installing additional LSP plugins..."
python3 -m pip install python-lsp-ruff python-lsp-black

# Install project dependencies for better analysis
echo "📦 Installing project dependencies..."
python3 -m pip install dspy sqlalchemy pathlib

# Create LSP configuration
echo "⚙️ Creating LSP configuration..."
cat > .pylsp.json << 'EOF'
{
  "plugins": {
    "pycodestyle": {
      "enabled": true,
      "maxLineLength": 100
    },
    "flake8": {
      "enabled": true,
      "maxLineLength": 100
    },
    "pylint": {
      "enabled": false
    },
    "rope_completion": {
      "enabled": true
    },
    "rope_autoimport": {
      "enabled": true,
      "memory": true
    },
    "jedi_completion": {
      "fuzzy": true,
      "include_params": true
    },
    "jedi_hover": {
      "enabled": true
    },
    "jedi_references": {
      "enabled": true
    },
    "jedi_signature_help": {
      "enabled": true
    },
    "jedi_symbols": {
      "enabled": true,
      "all_scopes": true
    }
  }
}
EOF

echo "✅ Python LSP setup complete!"
echo ""
echo "Usage:"
echo "  # Start LSP server"
echo "  pylsp"
echo ""
echo "  # Test LSP functionality"
echo "  python3 -c 'import pylsp; print(\"LSP ready!\")'"
echo ""
echo "Configure your editor to use: pylsp"