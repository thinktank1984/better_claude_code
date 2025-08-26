# LSP Claude Code Integration

## IDE Connection Overview

Claude Code connects with the IDE through MCP (Model Context Protocol) servers that provide programmatic access to IDE functionality.

## Available IDE Integration Tools

### Language Server Protocol Integration
- `mcp__ide__getDiagnostics` - Get language diagnostics (errors, warnings) from VS Code
  - Can target specific files or get diagnostics for entire workspace
  - Returns structured diagnostic information with severity levels
- `mcp__ide__executeCode` - Execute Python code in Jupyter kernels
  - Persistent kernel state across executions
  - Real-time output and error handling

### File System Access

#### File Operations
- **Read** - MCP-native file reading tool with enhanced capabilities
  - Direct filesystem access (bypasses LSP)
  - Supports text files, images, Jupyter notebooks
  - Line-based reading with customizable limits (offset/limit parameters)
  - Automatic truncation for large files (2000 char line limit)
  - Returns content in cat -n format with line numbers
  - Multi-format detection and processing
- **Write** - Create new files or overwrite existing ones
  - Requires prior Read for existing files
  - Absolute path required
- **Edit** - Precise string replacement in files
  - Exact string matching with context awareness
  - Replace all occurrences option
- **MultiEdit** - Atomic multi-operation file editing
  - Sequential edits applied as single transaction
  - All-or-nothing approach ensures consistency

#### Search and Discovery
- **Grep** - Powerful regex search using ripgrep
  - Content search with context lines (-A, -B, -C)
  - File type filtering and glob patterns
  - Multiple output modes: content, files, count
  - Case-insensitive and multiline search options
- **Glob** - Fast file pattern matching
  - Supports complex glob patterns (**.js, src/**/*.ts)
  - Sorted by modification time
  - Directory-specific searches
- **LS** - Directory listing and navigation
  - Absolute path directory browsing
  - Glob pattern exclusions
  - File and directory enumeration

### Development Environment Access
- VS Code Server running on port 6600 (web-based IDE)
- Jupyter notebooks on port 8888
- Terminal access via TTYD on port 7681

## Integration Capabilities

The MCP connection allows Claude Code to:

1. **Real-time Code Analysis**
   - Read and analyze code in real-time
   - Access compiler/linter diagnostics
   - Get immediate feedback from development tools

2. **Code Execution**
   - Execute code and see results
   - Run tests and get feedback
   - Work with Jupyter kernels

3. **Precise Code Editing**
   - Make edits using both line-based and symbol-based editing
   - Navigate code using semantic understanding
   - Maintain code style and conventions

4. **Direct Environment Access**
   - Work directly with the codebase without copy-paste
   - Access the full development environment through Docker containers
   - Integrate with existing development workflows

## Technical Implementation

The integration uses:
- **MCP Protocol** for tool communication and file system access
- **Docker Containers** for isolated development environment
- **VS Code Language Server** for diagnostics and IntelliSense
- **Jupyter Kernels** for code execution
- **File System Watchers** for real-time updates

### Tool Architecture
- **MCP-Native Tools**: File operations (Read, Write, Edit) bypass LSP for direct filesystem access
- **LSP Integration**: Diagnostics and language features through VS Code Language Server
- **Hybrid Approach**: Combines MCP tools with LSP capabilities for comprehensive IDE integration
- **Enhanced File Handling**: MCP tools provide AI-optimized features beyond standard OS operations

This seamless integration enables Claude Code to function as a true development partner, working directly within your existing IDE and development environment.

## Example Usage Patterns

### Getting Diagnostics
```python
# Get all diagnostics for the workspace
diagnostics = mcp__ide__getDiagnostics()

# Get diagnostics for a specific file
file_diagnostics = mcp__ide__getDiagnostics(uri="file:///path/to/file.py")
```

### Code Execution
```python
# Execute Python code in Jupyter kernel
result = mcp__ide__executeCode(code="print('Hello from Claude Code!')")
```

### File System Operations

#### Reading Files
```python
# Read entire file
content = Read(file_path="/absolute/path/to/file.py")

# Read specific line range
partial = Read(file_path="/path/to/large_file.py", offset=100, limit=50)

# Read Jupyter notebook
notebook = Read(file_path="/path/to/notebook.ipynb")
```

#### Creating and Editing Files
```python
# Create new file
Write(file_path="/path/to/new_file.py", content="print('Hello World')")

# Single edit operation
Edit(
    file_path="/path/to/file.py",
    old_string="def old_function():",
    new_string="def new_function():"
)

# Multiple atomic edits
MultiEdit(
    file_path="/path/to/file.py",
    edits=[
        {"old_string": "import os", "new_string": "import os\nimport sys"},
        {"old_string": "def main():", "new_string": "def main() -> None:"}
    ]
)
```

#### Search Operations
```python
# Search file contents with regex
Grep(pattern="function\\s+\\w+", type="py", output_mode="content")

# Find files by pattern
Glob(pattern="**/*.{ts,tsx}", path="/src")

# Search with context lines
Grep(pattern="TODO", glob="*.py", output_mode="content", -B=2, -A=2)

# List directory contents
LS(path="/absolute/path/to/directory", ignore=["node_modules", "*.log"])
```

### Typical Workflow
1. **Discovery**: Use `Glob` and `LS` to explore project structure
2. **Search**: Use `Grep` to find specific code patterns or functions
3. **Analysis**: Use `Read` to examine files and `getDiagnostics` for issues
4. **Code Editing**: Make precise edits using `Edit`/`MultiEdit` tools
5. **Creation**: Use `Write` for new files when necessary
6. **Validation**: Execute code or run tests to verify changes
7. **Iteration**: Repeat cycle until task completion

### Advanced Search Patterns
```python
# Find all React components
Grep(pattern="export\\s+(default\\s+)?function\\s+\\w+", type="js", glob="**/*.tsx")

# Search for specific imports
Grep(pattern="import.*from\\s+['\"]react['\"]", output_mode="files_with_matches")

# Find TODOs with context
Grep(pattern="TODO|FIXME|HACK", output_mode="content", -B=1, -A=3, -i=True)

# Locate configuration files
Glob(pattern="**/config.{js,json,yaml,yml}")
```

## Complete Tool Inventory from npm Package

### Core File Operations
- **FileReadInput** (`Read`) - Read files with offset/limit support
- **FileWriteInput** (`Write`) - Write/create files  
- **FileEditInput** (`Edit`) - Single string replacement editing
- **FileMultiEditInput** (`MultiEdit`) - Multiple atomic edits
- **NotebookEditInput** - Jupyter notebook cell editing

### Search & Discovery Tools
- **GrepInput** (`Grep`) - Regex search using ripgrep with:
  - Context lines (-A, -B, -C)
  - Output modes (content, files_with_matches, count)
  - File type filtering, glob patterns
  - Case-insensitive and multiline search
- **GlobInput** (`Glob`) - File pattern matching
- **LsInput** (`LS`) - Directory listing with ignore patterns

### System & Execution Tools
- **BashInput** (`Bash`) - Command execution with:
  - Background execution support
  - Sandboxed mode for safe operations
  - Custom shell executable option
- **BashOutputInput** - Read background command output
- **KillShellInput** - Terminate background shells

### Advanced Tools
- **AgentInput** (`Task`) - Launch specialized sub-agents
- **TodoWriteInput** - Task management and tracking
- **WebFetchInput** - Web content retrieval and processing
- **WebSearchInput** - Web search with domain filtering
- **McpInput** - MCP server integration
- **ReadMcpResourceInput** - Read MCP resources
- **ListMcpResourcesInput** - List available MCP resources
- **ExitPlanModeInput** - Plan mode management

## Tools vs LSP: When Claude Code Uses Each

### **Tools (MCP-Native) - Direct Actions**
Claude Code uses **tools** for:
- **File manipulation**: Read, Write, Edit, MultiEdit
- **Search operations**: Grep, Glob, LS  
- **Command execution**: Bash, background processes
- **Code execution**: Jupyter kernel interactions via `mcp__ide__executeCode`
- **Task management**: TodoWrite, Agent spawning

**Key characteristic**: Tools perform **actions** and **modifications**

### **LSP Integration - Information Gathering**
Claude Code uses **LSP** for:
- **Diagnostics**: `mcp__ide__getDiagnostics` - Get compiler/linter errors
- **Language intelligence**: IntelliSense, symbol information, hover details
- **Real-time analysis**: Type checking, syntax validation
- **IDE state**: Current file context, cursor position

**Key characteristic**: LSP provides **read-only information** and **language services**

### **Practical Division**
```python
# TOOLS - Action/Modification
Read(file_path="/src/main.py")           # Direct file access
Edit(file_path="/src/main.py", ...)     # Modify file content
Bash(command="npm test")                 # Execute commands

# LSP - Information/Analysis  
mcp__ide__getDiagnostics()               # Get current errors
mcp__ide__executeCode(code="...")        # Execute in Jupyter kernel
```

### **Why This Architecture?**

**Tools bypass LSP because:**
- **Performance**: Direct filesystem access is faster
- **Reliability**: No dependency on LSP server state
- **AI-Optimized**: Built specifically for Claude's needs (line numbering, truncation)
- **Atomic Operations**: MultiEdit ensures consistency

**LSP integration provides:**
- **Language expertise**: Compiler-level understanding
- **IDE synchronization**: Real-time workspace state
- **Developer context**: What the developer sees in their IDE

### **Hybrid Workflow Example**
```python
# 1. Get current issues (LSP)
diagnostics = mcp__ide__getDiagnostics()

# 2. Search for related code (Tools)
files = Grep(pattern="function handleError", output_mode="files_with_matches")

# 3. Read and analyze (Tools)
content = Read(file_path=files[0])

# 4. Make fixes (Tools)
Edit(file_path=files[0], old_string="old code", new_string="fixed code")

# 5. Verify fixes (LSP)
new_diagnostics = mcp__ide__getDiagnostics()
```

## Function-Level Access: Current Limitations

### **No Direct Function Reading**
Claude Code **cannot directly read a specific function** through either Read or LSP:

**Read Tool Limitations:**
- **Line-based only**: Read(file_path, offset, limit) reads by line numbers
- **No semantic awareness**: Doesn't understand code structure
- **Manual targeting**: Must know the line range where function exists

**LSP Limitations:**
- **Limited LSP tools**: Only `mcp__ide__getDiagnostics` and `mcp__ide__executeCode`
- **No symbol navigation**: Missing "go to definition" capabilities
- **No semantic queries**: Can't ask "show me function X"

### **How Claude Code Actually Finds Functions**

**1. Search + Read Pattern:**
```python
# Find function location
files = Grep(pattern="def my_function", output_mode="content", -n=True)
# Output shows: /path/file.py:45:def my_function():

# Read around that area
content = Read(file_path="/path/file.py", offset=40, limit=20)
```

**2. Full File Read + Analysis:**
```python
# Read entire file
content = Read(file_path="/path/file.py")
# Claude analyzes content to locate function
```

**3. Advanced Search with Context:**
```python
# Find function with surrounding context
Grep(pattern="def my_function", output_mode="content", -B=2, -A=10)
```

### **Missing LSP Capabilities**
```python
# These DON'T exist in Claude Code
mcp__ide__goToDefinition(symbol="my_function")      # ❌ Not available
mcp__ide__findReferences(symbol="my_function")      # ❌ Not available
mcp__ide__getSymbols(file_path="/path/file.py")     # ❌ Not available
mcp__ide__getRange(symbol="my_function")            # ❌ Not available
```

### **Workaround: Semantic Search Patterns**

**Function definitions:**
```python
Grep(pattern="def\\s+my_function\\s*\\(", output_mode="content", -A=20)
```

**Class methods:**
```python
Grep(pattern="class\\s+\\w+.*:", output_mode="content", -A=50)
```

**Function calls:**
```python
Grep(pattern="my_function\\s*\\(", output_mode="content", -B=2, -A=2)
```

### **Architecture Trade-offs**
**Current approach prioritizes:**
- **Simplicity**: Read tool is fast and reliable
- **Language agnostic**: Works with any file type
- **Direct control**: No dependency on LSP server capabilities
- **AI-friendly**: Claude can pattern match and analyze text content

**Missing semantic intelligence** means Claude Code relies on:
1. **Pattern matching** (Grep with regex)
2. **Context reading** (Read with offsets)  
3. **Claude's language understanding** to parse file contents

## Key Architecture Insights

### Tool Implementation
- All tools are defined in **TypeScript interfaces** with JSON Schema backing
- Tools are **MCP-native** (not LSP-dependent) for direct filesystem access
- **Sandboxed execution** available for safe command operations
- **Background processing** supported for long-running commands

### File Operations
- **Atomic operations** (MultiEdit ensures all-or-nothing edits)
- **Line-based reading** with offset/limit for large files
- **Absolute paths required** for all file operations
- **Multi-format support** (text, images, Jupyter notebooks)

## Benefits

- **Zero Context Switching**: Work entirely within your IDE environment
- **Real-time Feedback**: Immediate access to compiler/linter output
- **Persistent State**: Jupyter kernels maintain state across interactions
- **Atomic Operations**: Multi-file edits ensure consistency
- **Development Workflow Integration**: Fits naturally into existing processes
- **Production-Ready Tools**: Actual CLI implementation with comprehensive TypeScript definitions