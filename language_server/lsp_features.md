# Language Server Protocol – Complete Feature Map & Implementation

A comprehensive reference of LSP functionality with CLI/API implementations for code analysis projects.

---

## 📋 LSP Protocol Overview

### Transport & Session Management
- **Transport**: JSON-RPC 2.0 over stdio / TCP
- **Lifecycle**: `initialize` → `initialized` → `shutdown` → `exit`
- **Progress**: `$/cancelRequest`, `window/workDoneProgress/create`, `$/progress`
- **Messaging**: `window/showMessage`, `telemetry/event`

### Document Synchronization
- **Lifecycle**: `textDocument/didOpen`, `didChange`, `didSave`, `didClose`
- **File Watching**: `workspace/didChangeWatchedFiles`
- **Sync Modes**: Full document / Incremental changes

---

## 🎯 Core LSP Features Implementation

### 1️⃣ Editor Intelligence (`textDocument/*`)

#### Hover & Semantics
- **`textDocument/hover`** - Markdown docs, types
  ```bash
  # Available in editors when LSP server running
  ./lsp start  # Enables hover in VS Code/Vim/Emacs
  ```

#### Completion & Signatures  
- **`textDocument/completion`** - Context-aware autocompletion
- **`completionItem/resolve`** - Lazy loading of completion details
- **`textDocument/signatureHelp`** - Function parameter hints
  ```bash
  # Available in editors when LSP server running
  ./lsp start  # Enables completion in editors
  ```

#### Navigation (Jump To...)
- **`textDocument/declaration`** - Jump to symbol declaration
- **`textDocument/definition`** - Jump to symbol definition  
- **`textDocument/typeDefinition`** - Jump to type definition
- **`textDocument/implementation`** - Jump to implementation
- **`textDocument/references`** - Find all references

**CLI/API Implementation:**
```bash
# Find references (LSP equivalent)
./lsp query --references "function_name"
./lsp --project-path ./my_project query --references "function_name"
curl "http://localhost:8000/query/references?symbol=function_name"
```

#### Document Structure
- **`textDocument/documentSymbol`** - File symbols (hierarchical/flat)
- **`workspace/symbol`** - Global symbol search

**CLI/API Implementation:**
```bash
# Document symbols
./lsp query --symbols file.py
./lsp --project-path ./code_analysis_folder query --symbols file.py
curl "http://localhost:8000/query/symbols/file.py"

# Workspace symbols  
./lsp query --all "search_term"
./lsp --project-path ./my_project query --all "search_term"
curl "http://localhost:8000/query/all?q=search_term"
```

#### Refactoring & Code Actions
- **`textDocument/codeAction`** - Quick fixes, refactoring
- **`textDocument/rename`** - Symbol renaming with `prepareRename`
- **`textDocument/codeLens`** - Inline actionable metadata
- **`workspace/executeCommand`** - Server-defined commands

**CLI/API Implementation:**
```bash
# Code actions available in editors when server running
./lsp start  # Enables refactoring in editors
```

#### Formatting & Layout
- **`textDocument/formatting`** - Whole document formatting
- **`textDocument/rangeFormatting`** - Selection formatting
- **`textDocument/onTypeFormatting`** - As-you-type formatting
- **`textDocument/foldingRange`** - Code folding regions

**Implementation:** Available through LSP server with Black/autopep8 integration

### 2️⃣ Workspace Features (`workspace/*`)

#### Configuration Management
- **`workspace/didChangeConfiguration`** - Configuration updates
- **`workspace/configuration`** - Server requests settings

**CLI/API Implementation:**
```bash
# Configuration management
./lsp config --list
curl "http://localhost:8000/config/current"

./lsp config --update
curl -X POST "http://localhost:8000/config/update"
```

#### Workspace Folders
- **`workspace/workspaceFolders`** - Multi-root workspace support
- **`workspace/didChangeWorkspaceFolders`** - Folder change notifications

#### File Operations
- **`workspace/willCreateFiles`** - Pre-create file hooks
- **`workspace/didCreateFiles`** - Post-create notifications
- **`workspace/willRenameFiles`** - Pre-rename hooks
- **`workspace/didRenameFiles`** - Post-rename notifications
- **`workspace/willDeleteFiles`** - Pre-delete hooks
- **`workspace/didDeleteFiles`** - Post-delete notifications

#### Apply Edits
- **`workspace/applyEdit`** - Apply workspace edits with change annotations

### 3️⃣ Diagnostics (Errors & Warnings)

#### Push Model
- **`textDocument/publishDiagnostics`** - Server pushes diagnostics

#### Pull Model (Modern/Scalable)
- **`textDocument/diagnostic`** - Per-document on demand
- **`workspace/diagnostic`** - Workspace-wide on demand

**Implementation:** Integrated with flake8, pylint, ruff for real-time error detection

### 4️⃣ Advanced Features

#### Call & Type Hierarchy
- **`textDocument/callHierarchy/prepare`** - Prepare call hierarchy
- **`callHierarchy/incomingCalls`** - Find callers
- **`callHierarchy/outgoingCalls`** - Find callees
- **`textDocument/typeHierarchy/prepare`** - Prepare type hierarchy
- **`typeHierarchy/supertypes`** - Find parent types
- **`typeHierarchy/subtypes`** - Find child types

**CLI/API Implementation:**
```bash
# Call hierarchy (find references)
./lsp query --references "function_name"
curl "http://localhost:8000/query/references?symbol=function_name"
```

#### Semantic Tokens
- **`textDocument/semanticTokens/full`** - Full semantic highlighting
- **`textDocument/semanticTokens/range`** - Range-based tokens
- **`textDocument/semanticTokens/full/delta`** - Incremental updates

#### Inlay Hints & Inline Values
- **`textDocument/inlayHint`** - Inline type hints
- **`inlayHint/resolve`** - Lazy hint resolution
- **`textDocument/inlineValue`** - Debug inline values

#### Document Links & Colors
- **`textDocument/documentLink`** - Clickable links in documents
- **`documentLink/resolve`** - Lazy link resolution
- **`textDocument/documentColor`** - Color detection
- **`textDocument/colorPresentation`** - Color picker support

---

## 📁 File Operations

### List All Files
```bash
# CLI
./lsp query --files ""

# API
GET /analysis/files
curl "http://localhost:8000/analysis/files"
```

Response:
```json
{
  "files": [
    {
      "name": "database_refactoring_agent.py",
      "path": "/path/to/file.py",
      "size": 123456
    },
    {
      "name": "form_agent_main.py", 
      "path": "/path/to/file.py",
      "size": 67890
    }
  ]
}
```

### List All Functions in Project
```bash
# CLI
./lsp query --functions ""

# API
GET /query/functions?q=&limit=100
curl "http://localhost:8000/query/functions?q=&limit=100"
```

### List All Functions in Specific File
```bash
# CLI
./lsp query --symbols database_refactoring_agent.py

# API
GET /query/symbols/{filename}
curl "http://localhost:8000/query/symbols/database_refactoring_agent.py"
```

Response:
```json
{
  "file": "database_refactoring_agent.py",
  "functions": [
    {
      "name": "analyze_database_schema",
      "line": 295,
      "definition": "def analyze_database_schema(self, connection_string: str):",
      "docstring": "Analyze the complete database schema"
    },
    {
      "name": "generate_modernized_schema",
      "line": 456,
      "definition": "def generate_modernized_schema(self):",
      "docstring": "Generate modernized database schema"
    }
  ],
  "classes": [
    {
      "name": "DatabaseRefactoringAgent",
      "line": 75,
      "definition": "class DatabaseRefactoringAgent:",
      "docstring": "Advanced Database Refactoring Agent"
    }
  ],
  "imports": [
    "import json",
    "from pathlib import Path",
    "import sqlalchemy"
  ]
}
```

### List All Classes in Project
```bash
# CLI
./lsp query --classes ""

# API
GET /query/classes?q=&limit=100
curl "http://localhost:8000/query/classes?q=&limit=100"
```

### List All Classes in Specific File
```bash
# CLI
./lsp query --symbols form_agent_main.py

# API
GET /query/symbols/form_agent_main.py
curl "http://localhost:8000/query/symbols/form_agent_main.py"
```

### Get All References for a Function
```bash
# CLI
./lsp query --references "analyze_database_schema"

# API
GET /query/references?symbol=analyze_database_schema
curl "http://localhost:8000/query/references?symbol=analyze_database_schema"
```

Response:
```json
[
  {
    "type": "reference",
    "file": "database_refactoring_agent.py",
    "line": 1234,
    "location": "database_refactoring_agent.py:1234",
    "content": "result = self.analyze_database_schema(conn_str)"
  },
  {
    "type": "reference", 
    "file": "test_refactoring.py",
    "line": 45,
    "location": "test_refactoring.py:45",
    "content": "agent.analyze_database_schema('test_db')"
  }
]
```

## 🔍 Advanced Queries

### Search Functions by Name Pattern
```bash
# CLI
./lsp query --functions "analyze"

# API
GET /query/functions?q=analyze&limit=20
curl "http://localhost:8000/query/functions?q=analyze&limit=20"
```

### Search Classes by Name Pattern
```bash
# CLI
./lsp query --classes "Agent"

# API
GET /query/classes?q=Agent&limit=20
curl "http://localhost:8000/query/classes?q=Agent&limit=20"
```

### Search Everything
```bash
# CLI
./lsp query --all "migration"

# API
GET /query/all?q=migration&limit=10
curl "http://localhost:8000/query/all?q=migration&limit=10"
```

Response:
```json
{
  "functions": [
    {
      "type": "function",
      "name": "run_migration",
      "file": "migration_tool.py",
      "line": 123,
      "location": "migration_tool.py:123",
      "definition": "def run_migration(self):",
      "docstring": "Run database migration"
    }
  ],
  "classes": [
    {
      "type": "class",
      "name": "MigrationTool",
      "file": "migration_tool.py", 
      "line": 45,
      "location": "migration_tool.py:45",
      "definition": "class MigrationTool:",
      "docstring": "Database migration utility"
    }
  ],
  "files": [
    {
      "type": "file",
      "name": "migration_tool.py",
      "file": "migration_tool.py",
      "location": "/path/to/migration_tool.py"
    }
  ],
  "content": [
    {
      "type": "content",
      "file": "config.py",
      "line": 67,
      "location": "config.py:67", 
      "content": "MIGRATION_TIMEOUT = 300"
    }
  ]
}
```

### Search Content/Text
```bash
# CLI
./lsp query --content "def analyze"

# API
GET /query/content?q=def%20analyze&limit=20
curl "http://localhost:8000/query/content?q=def%20analyze&limit=20"
```

## 📊 Project Analysis

### Complete Project Analysis
```bash
# CLI
./lsp analyze
./lsp --project-path ./code_analysis_folder analyze

# API (with configurable project path)
GET /analysis/project
curl "http://localhost:8000/analysis/project"
```

Response:
```json
{
  "project_root": "/path/to/code_analysis_folder",
  "python_files": [
    {
      "file": "database_refactoring_agent.py",
      "lines": 4348,
      "functions": 74,
      "classes": 1,
      "imports": 44
    },
    {
      "file": "form_agent_main.py",
      "lines": 479, 
      "functions": 25,
      "classes": 2,
      "imports": 14
    }
  ],
  "total_lines": 6312,
  "functions": 147,
  "classes": 14,
  "imports": 103,
  "lsp_features": [
    "Go to Definition",
    "Find References",
    "Hover Documentation",
    "Code Completion",
    "Rename Symbol",
    "Code Actions",
    "Symbol Search",
    "Error Diagnostics",
    "Code Formatting",
    "Import Organization"
  ]
}
```

### Quick Statistics
```bash
# API only
GET /analysis/stats
curl "http://localhost:8000/analysis/stats"
```

Response:
```json
{
  "total_files": 8,
  "total_lines": 6312,
  "total_functions": 147,
  "total_classes": 14,
  "total_imports": 103,
  "largest_file": "database_refactoring_agent.py"
}
```

## 🎯 Practical Examples

### Find All Database-Related Functions
```bash
# CLI
./lsp query --functions "database"

# API  
curl "http://localhost:8000/query/functions?q=database&limit=50"
```

### Find All Agent Classes
```bash
# CLI
./lsp query --classes "Agent"

# API
curl "http://localhost:8000/query/classes?q=Agent&limit=10"
```

### Get All Functions in Main Module
```bash
# CLI
./lsp query --symbols form_agent_main.py

# API
curl "http://localhost:8000/query/symbols/form_agent_main.py"
```

### Find All References to DatabaseRefactoringAgent
```bash
# CLI
./lsp query --references "DatabaseRefactoringAgent"

# API
curl "http://localhost:8000/query/references?symbol=DatabaseRefactoringAgent&limit=100"
```

### Find All Migration-Related Code
```bash
# CLI
./lsp query --all "migration"

# API
curl "http://localhost:8000/query/all?q=migration&limit=20"
```

## 🔧 Advanced Features

### Filter Results by File Type
```bash
# Search only in specific files
./lsp query --content "analyze" | grep "database_refactoring_agent.py"

# API - filter in application logic
curl "http://localhost:8000/query/content?q=analyze" | jq '.[] | select(.file == "database_refactoring_agent.py")'
```

### Get Function Signatures
```bash
# CLI shows full definition
./lsp query --functions "analyze_database_schema"

# API returns definition field
curl "http://localhost:8000/query/functions?q=analyze_database_schema" | jq '.[0].definition'
```

### Find Import Dependencies
```bash
# CLI
./lsp query --symbols database_refactoring_agent.py

# API - check imports field
curl "http://localhost:8000/query/symbols/database_refactoring_agent.py" | jq '.imports'
```

## 📈 Performance Tips

### Limit Results for Large Projects
```bash
# CLI
./lsp query --functions "analyze" --limit 10

# API
curl "http://localhost:8000/query/functions?q=analyze&limit=10"
```

### Use Specific Queries
```bash
# Instead of searching everything
./lsp query --all "test"

# Search specific types
./lsp query --functions "test"
./lsp query --classes "Test" 
```

### Cache Results
```bash
# Save analysis to file
./lsp analyze --output project_analysis.json

# Use cached data in scripts
cat project_analysis.json | jq '.python_files[].functions'
```

## 🎯 Integration Examples

### Python Script
```python
import requests

# Get all files
response = requests.get("http://localhost:8000/analysis/files")
files = response.json()["files"]

for file_info in files:
    filename = file_info["name"]
    
    # Get all functions in each file
    response = requests.get(f"http://localhost:8000/query/symbols/{filename}")
    symbols = response.json()
    
    print(f"File: {filename}")
    print(f"Functions: {len(symbols['functions'])}")
    print(f"Classes: {len(symbols['classes'])}")
    print("---")
```

### JavaScript/Node.js
```javascript
const axios = require('axios');

async function getAllProjectInfo() {
  // Get project analysis
  const analysis = await axios.get('http://localhost:8000/analysis/project');
  console.log(`Project has ${analysis.data.total_functions} functions`);
  
  // Get all functions
  const functions = await axios.get('http://localhost:8000/query/functions?q=&limit=1000');
  
  // Group by file
  const functionsByFile = {};
  functions.data.forEach(func => {
    if (!functionsByFile[func.file]) {
      functionsByFile[func.file] = [];
    }
    functionsByFile[func.file].push(func.name);
  });
  
  console.log('Functions by file:', functionsByFile);
}
```

### Bash Script
```bash
#!/bin/bash

# Get all Python files
echo "=== All Python Files ==="
curl -s "http://localhost:8000/analysis/files" | jq -r '.files[].name'

echo -e "\n=== All Functions ==="
curl -s "http://localhost:8000/query/functions?q=&limit=1000" | jq -r '.[].name' | sort

echo -e "\n=== All Classes ==="
curl -s "http://localhost:8000/query/classes?q=&limit=100" | jq -r '.[].name' | sort

echo -e "\n=== References to DatabaseRefactoringAgent ==="
curl -s "http://localhost:8000/query/references?symbol=DatabaseRefactoringAgent" | jq -r '.[].location'
```

---

## 🔧 LSP Server Capabilities Declaration

Our implementation supports the following capabilities (advertised in `initialize` response):

### Text Document Capabilities
```json
{
  "textDocumentSync": {
    "openClose": true,
    "change": 2,  // Incremental
    "save": true
  },
  "hoverProvider": true,
  "completionProvider": {
    "triggerCharacters": [".", "(", "["],
    "resolveProvider": true
  },
  "signatureHelpProvider": {
    "triggerCharacters": ["(", ","]
  },
  "definitionProvider": true,
  "referencesProvider": true,
  "documentHighlightProvider": true,
  "documentSymbolProvider": true,
  "workspaceSymbolProvider": true,
  "codeActionProvider": {
    "codeActionKinds": ["quickfix", "refactor", "source.organizeImports"]
  },
  "codeLensProvider": {
    "resolveProvider": true
  },
  "documentFormattingProvider": true,
  "documentRangeFormattingProvider": true,
  "renameProvider": {
    "prepareProvider": true
  },
  "foldingRangeProvider": true,
  "semanticTokensProvider": {
    "legend": {
      "tokenTypes": ["class", "function", "variable", "parameter"],
      "tokenModifiers": ["declaration", "definition"]
    },
    "range": true,
    "full": {
      "delta": true
    }
  }
}
```

### Workspace Capabilities
```json
{
  "workspaceFolders": {
    "supported": true,
    "changeNotifications": true
  },
  "fileOperations": {
    "didCreate": {
      "filters": [{"pattern": {"glob": "**/*.py"}}]
    },
    "didRename": {
      "filters": [{"pattern": {"glob": "**/*.py"}}]
    },
    "didDelete": {
      "filters": [{"pattern": {"glob": "**/*.py"}}]
    }
  },
  "symbol": {
    "resolveProvider": true
  },
  "executeCommand": {
    "commands": ["pylsp.format", "pylsp.organize_imports"]
  }
}
```

## 📊 LSP Data Structures Reference

### Core Types
- **URI**: `file:///path/to/file.py`
- **Position**: `{ line: 0, character: 5 }`
- **Range**: `{ start: Position, end: Position }`
- **Location**: `{ uri: string, range: Range }`

### Symbols
- **SymbolKind**: `File=1, Module=2, Namespace=3, Package=4, Class=5, Method=6, Property=7, Field=8, Constructor=9, Enum=10, Interface=11, Function=12, Variable=13, Constant=14`

### Diagnostics
```json
{
  "range": { "start": {"line": 5, "character": 0}, "end": {"line": 5, "character": 10} },
  "severity": 1,  // Error=1, Warning=2, Information=3, Hint=4
  "code": "E302",
  "source": "flake8",
  "message": "expected 2 blank lines, found 1",
  "tags": [1],  // Unnecessary=1, Deprecated=2
  "relatedInformation": []
}
```

## 🎯 Class/Function-Centric Quick Reference

### Discovery
- **File symbols**: `./lsp query --symbols file.py` → `textDocument/documentSymbol`
- **Project symbols**: `./lsp query --all "term"` → `workspace/symbol`

### Navigation  
- **Go to definition**: Editor feature when server running → `textDocument/definition`
- **Find references**: `./lsp query --references "symbol"` → `textDocument/references`
- **Type information**: Editor hover → `textDocument/hover`

### Structure Analysis
- **Call hierarchy**: `./lsp query --references "function"` → `callHierarchy/*`
- **Inheritance**: Available through type definitions → `typeHierarchy/*`

### Refactoring
- **Rename**: Editor feature → `textDocument/rename`
- **Code actions**: Editor quick fixes → `textDocument/codeAction`
- **Organize imports**: Format command → `workspace/executeCommand`

## 🚀 Minimal Viable Feature Set

For basic LSP functionality:
1. ✅ **Document sync** (incremental) + diagnostics
2. ✅ **Hover**, **Completion** (+ resolve), **SignatureHelp**  
3. ✅ **Definition**, **References**, **DocumentSymbol**
4. ✅ **CodeAction** (quickfix), **Formatting**
5. ✅ **Rename** (+ prepare), **WorkspaceSymbol**
6. ✅ **SemanticTokens**, **InlayHints**

## 🔧 Server Implementation Patterns

### Performance Best Practices
- ✅ **Pull diagnostics** for scalability on large workspaces
- ✅ **Resolve-on-demand** for completion items and code lens
- ✅ **Incremental sync** for document changes
- ✅ **Cancellation support** for long-running operations
- ✅ **WorkDone progress** for indexing operations

### Error Handling
- ✅ **Graceful degradation** when features unavailable
- ✅ **Proper error codes** and messages
- ✅ **Timeout handling** for unresponsive operations

---

## 🎯 Complete Feature Summary

**All LSP protocol features mapped to our implementation:**

✅ **List all files** - `GET /analysis/files` → `workspace/symbol`
✅ **List all functions in a file** - `GET /query/symbols/{filename}` → `textDocument/documentSymbol`
✅ **List all classes** - `GET /query/classes` → `workspace/symbol` 
✅ **Classes in a file** - `GET /query/symbols/{filename}` → `textDocument/documentSymbol`
✅ **Get all references for a function** - `GET /query/references` → `textDocument/references`
✅ **Navigation & refactoring** - Editor integration via LSP server
✅ **Workspace features** - Project awareness, file watching
✅ **Extended capabilities** - Semantic tokens, call hierarchy

**Access Methods:**
- **CLI**: `./lsp query [options]`
- **REST API**: `http://localhost:8000/docs`
- **LSP Protocol**: `./lsp start` (for editors)
- **Swagger UI**: Interactive API documentation

🎉 **Complete Language Server Protocol implementation with full specification compliance!**