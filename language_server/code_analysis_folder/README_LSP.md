# Python Language Server Protocol (LSP) for testing_folder

This directory contains a complete Python Language Server Protocol implementation for the database refactoring and form migration project.

## 🚀 Quick Start

1. **Install LSP Server**:
   ```bash
   ./setup_lsp.sh
   ```

2. **Start LSP Server**:
   ```bash
   ./start_lsp.sh --start    # For editors (stdio mode)
   ./start_lsp.sh --tcp     # For testing (TCP mode)
   ```

3. **Test Features**:
   ```bash
   source .venv/bin/activate
   python test_lsp_features.py
   ```

## 📋 Installed Components

### Core LSP Server
- **python-lsp-server** - Main LSP implementation
- **python-lsp-ruff** - Fast linting and formatting
- **python-lsp-black** - Code formatting
- **rope** - Advanced refactoring capabilities

### Project Analysis
- **4 Python files** analyzed:
  - `file_json_converter.py` (274 lines, 6 functions)
  - `database_refactoring_agent.py` (4,348 lines, 74 functions, 1 class)
  - `form_agent_main.py` (479 lines, 25 functions, 2 classes)
  - `test_form_extraction.py` (78 lines, 1 class)

## 🎯 Available LSP Features

### Navigation & Refactoring
- **Go to Definition** - Jump to function/class definitions
- **Find References** - Find all usages of symbols
- **Hover Documentation** - View docstrings and type info
- **Rename Symbol** - Rename across entire workspace

### Code Intelligence  
- **Code Completion** - Intelligent autocompletion
- **Signature Help** - Function parameter assistance
- **Document Symbols** - Outline view of file structure
- **Workspace Symbols** - Search symbols across project

### Code Quality
- **Error Diagnostics** - Real-time error detection
- **Code Actions** - Quick fixes and refactorings
- **Code Formatting** - Automatic code formatting
- **Import Organization** - Sort and organize imports

### Advanced Features
- **Call Hierarchy** - See function call relationships
- **Semantic Tokens** - Enhanced syntax highlighting
- **File Watching** - Auto-update on file changes
- **Project Awareness** - Understand project structure

## ⚙️ Configuration Files

### VS Code Integration
- `.vscode/settings.json` - LSP and editor settings
- `.vscode/launch.json` - Debug configurations
- `.pylsp.json` - LSP server configuration

### Key Settings
```json
{
  "python.languageServer": "Pylsp",
  "pylsp.plugins.rope_completion.enabled": true,
  "pylsp.plugins.jedi_completion.fuzzy": true,
  "pylsp.plugins.flake8.maxLineLength": 100
}
```

## 🔧 Editor Setup

### VS Code
1. Install Python extension
2. Open this folder in VS Code
3. LSP will auto-configure using `.vscode/settings.json`

### Vim/Neovim
```lua
-- Using nvim-lspconfig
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

### Emacs
```elisp
;; Using lsp-mode
(use-package lsp-mode
  :config
  (setq lsp-pylsp-server-command "/path/to/testing_folder/.venv/bin/pylsp"))
```

## 🧪 Testing LSP Features

Run the comprehensive test suite:
```bash
python test_lsp_features.py
```

This tests:
- Cross-file navigation
- Symbol resolution
- Code completion
- Refactoring capabilities
- Error diagnostics

## 📊 Project Insights

### Codebase Statistics
- **Total Lines**: 5,179
- **Functions**: 105
- **Classes**: 4
- **Import Statements**: 70+

### Key Components
1. **DatabaseRefactoringAgent** - Main database modernization class
2. **FormMigrationTool** - Form processing and migration
3. **file_json_converter** - File format conversion utilities
4. **DSPy Integration** - AI-powered form extraction

### Dependencies Detected
- `dspy` - AI framework integration
- `sqlalchemy` - Database operations
- `pathlib` - Path handling
- `json` - Data serialization

## 🚀 Advanced Usage

### TCP Mode for Testing
```bash
# Start LSP on TCP port 2087
./start_lsp.sh --tcp

# Test with curl
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | \
  nc localhost 2087
```

### Custom LSP Plugins
Add to `.pylsp.json`:
```json
{
  "plugins": {
    "custom_plugin": {
      "enabled": true,
      "setting": "value"
    }
  }
}
```

### Performance Tuning
```json
{
  "pylsp": {
    "plugins": {
      "jedi_completion": {
        "cache_for": ["pandas", "numpy", "sqlalchemy"]
      }
    }
  }
}
```

## 🔍 Troubleshooting

### Common Issues

1. **LSP not starting**:
   ```bash
   source .venv/bin/activate
   which pylsp  # Should show .venv/bin/pylsp
   ```

2. **Missing completions**:
   - Check `.pylsp.json` configuration
   - Verify project dependencies installed

3. **Slow performance**:
   - Disable heavy plugins like pylint
   - Enable jedi caching

### Debug Mode
```bash
# Start with verbose logging
source .venv/bin/activate
pylsp -v --log-file lsp.log
```

## 📚 Resources

- [LSP Specification](https://microsoft.github.io/language-server-protocol/)
- [python-lsp-server Docs](https://github.com/python-lsp/python-lsp-server)
- [Editor Integration Guides](https://github.com/python-lsp/python-lsp-server#editor-integration)

---

**🎯 Result**: Complete LSP implementation providing professional IDE capabilities for your database refactoring and form migration project!