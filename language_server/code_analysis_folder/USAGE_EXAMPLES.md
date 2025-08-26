# LSP CLI Usage Examples

Complete examples for using the Language Server Protocol CLI tools.

## 🚀 Quick Start

```bash
# 1. Install LSP server
./lsp install

# 2. Check status
./lsp status

# 3. Start server for your editor
./lsp start

# 4. Or start TCP server for testing
./lsp start --tcp

# 5. Analyze your project
./lsp analyze
```

## 📋 Core Commands

### Installation & Setup
```bash
# Install LSP server with all plugins
./lsp install

# Force reinstallation
./lsp install --force

# Check what's installed
./lsp status
```

### Server Management
```bash
# Start in stdio mode (for editors)
./lsp start

# Start TCP server on default port (2087)
./lsp start --tcp

# Start on custom host/port
./lsp start --tcp --host 0.0.0.0 --port 3000

# Start with verbose logging
./lsp start --tcp -v

# Stop running server
./lsp stop

# Restart server
./lsp restart

# Restart with new options
./lsp restart --tcp --port 3000
```

### Development Tools
```bash
# Analyze project structure
./lsp analyze

# Save analysis to file
./lsp analyze --output project_analysis.json

# Test LSP functionality
./lsp test

# Test specific features
./lsp features
```

## 🔧 Advanced Usage

### Daemon Management
```bash
# Start as background daemon
./lsp daemon start

# Start daemon on custom port
./lsp daemon start --port 3000

# Check daemon status
./lsp daemon status

# Stop daemon
./lsp daemon stop

# Restart daemon
./lsp daemon restart
```

### Configuration Management
```bash
# List current configuration
./lsp config --list

# Set configuration values
./lsp config --set "plugins.flake8.enabled" true

# Generate editor configs
./lsp config --editor vscode
./lsp config --editor vim
./lsp config --editor emacs
```

### Direct LSP Communication
```bash
# Send initialize request
./lsp client --method initialize --params '{
  "processId": null,
  "rootUri": "file:///path/to/project",
  "capabilities": {}
}'

# Get workspace symbols
./lsp client --method "workspace/symbol" --params '{
  "query": "DatabaseRefactoringAgent"
}'

# Test hover functionality
./lsp client --method "textDocument/hover" --params '{
  "textDocument": {"uri": "file:///path/to/file.py"},
  "position": {"line": 10, "character": 5}
}'
```

## 📊 Monitoring & Debugging

### Server Status
```bash
# Detailed status
./lsp status

# Continuous monitoring
watch -n 2 './lsp status'

# Check logs
./lsp logs
```

### Performance Testing
```bash
# Basic functionality test
./lsp test

# Test with custom server
./lsp test --host localhost --port 3000

# Comprehensive feature testing
./lsp features
```

## 🎯 Editor Integration Examples

### VS Code
```bash
# Generate VS Code configuration
./lsp config --editor vscode

# Start server for VS Code
./lsp start

# VS Code will automatically connect via stdio
```

### Vim/Neovim
```lua
-- Add to your init.lua after running: ./lsp config --editor vim
require'lspconfig'.pylsp.setup{
  cmd = {"/path/to/testing_folder/.venv/bin/pylsp"},
  settings = {
    pylsp = {
      plugins = {
        rope_completion = { enabled = true },
        jedi_completion = { fuzzy = true }
      }
    }
  }
}
```

### Emacs (lsp-mode)
```elisp
;; Add to your config after running: ./lsp config --editor emacs
(use-package lsp-mode
  :config
  (setq lsp-pylsp-server-command "/path/to/testing_folder/.venv/bin/pylsp"))
```

## 🧪 Testing Scenarios

### Basic Functionality
```bash
# Test installation
./lsp status | grep "Installed: ✅"

# Test server startup
./lsp start --tcp &
sleep 2
./lsp status | grep "Running: ✅"
./lsp stop
```

### Feature Testing
```bash
# Test all LSP features
./lsp features

# Test specific functionality
./lsp test --host 127.0.0.1 --port 2087
```

### Project Analysis
```bash
# Basic analysis
./lsp analyze

# Detailed analysis with output
./lsp analyze --output analysis.json
cat analysis.json | jq '.python_files[] | select(.lines > 1000)'
```

## 🔍 Troubleshooting

### Common Issues

1. **Server won't start**:
   ```bash
   # Check installation
   ./lsp status
   
   # Reinstall if needed
   ./lsp install --force
   
   # Try verbose mode
   ./lsp start --tcp -v
   ```

2. **Connection issues**:
   ```bash
   # Check if port is in use
   lsof -i :2087
   
   # Try different port
   ./lsp start --tcp --port 3000
   ```

3. **Performance issues**:
   ```bash
   # Check server status
   ./lsp daemon status
   
   # Restart server
   ./lsp restart
   ```

### Debug Mode
```bash
# Start with maximum verbosity
./lsp start --tcp -v --port 2087

# Monitor in another terminal
./lsp test --host 127.0.0.1 --port 2087
```

## 📈 Workflow Examples

### Daily Development
```bash
# Morning startup
./lsp daemon start
./lsp status

# Throughout the day
./lsp analyze  # Check project changes

# End of day
./lsp daemon stop
```

### CI/CD Integration
```bash
#!/bin/bash
# ci_lsp_check.sh

# Install LSP
./lsp install

# Analyze project
./lsp analyze --output ci_analysis.json

# Test LSP functionality
./lsp start --tcp &
LSP_PID=$!
sleep 5

./lsp test
TEST_RESULT=$?

kill $LSP_PID
exit $TEST_RESULT
```

### Project Onboarding
```bash
# New team member setup
git clone <project>
cd testing_folder

# Setup LSP
./lsp install
./lsp config --editor vscode  # or vim, emacs

# Test everything works
./lsp start --tcp &
./lsp test
./lsp features
./lsp stop

echo "✅ LSP setup complete!"
```

## 🎯 Best Practices

1. **Use daemon mode for development**:
   ```bash
   ./lsp daemon start  # Start once
   # Daemon runs in background
   ./lsp daemon status  # Check periodically
   ```

2. **Regular health checks**:
   ```bash
   ./lsp status && ./lsp test
   ```

3. **Project analysis before major changes**:
   ```bash
   ./lsp analyze --output before_changes.json
   # Make changes
   ./lsp analyze --output after_changes.json
   diff before_changes.json after_changes.json
   ```

4. **Editor-specific optimization**:
   ```bash
   # For VS Code users
   ./lsp config --editor vscode
   ./lsp start  # stdio mode
   
   # For terminal editor users  
   ./lsp daemon start  # background mode
   ```

---

**🎉 You now have a complete LSP CLI toolkit for professional Python development!**