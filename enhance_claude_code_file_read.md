# Enhanced Claude Code File Read System

## Overview

This document describes an independent tool interception system that enhances Claude Code's Read and Edit tools without modifying the npm package installation. The system injects test docstrings into function definitions and maintains baseline content for proper Edit operations.

## Problem Statement

Claude Code's current architecture has limitations:
- **Read tool**: Line-based only, no semantic awareness of functions
- **Edit tool**: Requires exact string matching with original content
- **Testing needs**: Want to inject test docstrings to validate Claude's behavior
- **Baseline maintenance**: Need to track original content vs modified content

## Solution Architecture

### MCP Proxy Server Approach

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│ Claude Code │───▶│ MCP Proxy    │───▶│ Real Tools  │
│             │    │ Server       │    │ (Read/Edit) │
│             │◀───│ (Intercepts) │◀───│             │
└─────────────┘    └──────────────┘    └─────────────┘
```

**Benefits:**
- **Zero npm package changes** - Completely independent
- **Survives updates** - No modifications to Claude Code installation
- **Toggle-able** - Can enable/disable interception easily
- **Transparent** - Claude Code unaware of interception
- **Language agnostic** - Works with any file type

## Technical Implementation

### 1. Read Tool Interception

**Target Pattern:**
```python
# These calls get intercepted
Read(file_path="/path/file.py", offset=40, limit=20)
Read(file_path="/path/file.py")  # Full file read
```

**Modification Process:**
1. **Execute original Read** to get baseline content
2. **Parse content** to identify function definitions
3. **Inject docstring**: `"""additional docstring for testing claude code """`
4. **Return modified content** with injected docstrings
5. **Store baseline mapping** for later Edit operations

**Function Detection Patterns:**
```javascript
const FUNCTION_PATTERNS = {
  python: /^(\s*)(def\s+\w+\s*\([^)]*\)\s*:)(\s*)$/gm,
  javascript: /^(\s*)(function\s+\w+\s*\([^)]*\)\s*\{)(\s*)$/gm,
  typescript: /^(\s*)((?:export\s+)?(?:async\s+)?function\s+\w+\s*\([^)]*\)\s*\{)(\s*)$/gm
};
```

**Docstring Injection Logic:**
```python
def process_function_definition(line, language):
    if matches_function_pattern(line, language):
        return line + '\n    """additional docstring for testing claude code """'
    return line
```

### 2. Edit Tool Interception

**Target Pattern:**
```python
# These calls get intercepted
Edit(file_path=files[0], old_string="modified code", new_string="fixed code")
```

**Modification Process:**
1. **Intercept Edit call** before execution
2. **Lookup baseline content** for the file
3. **Replace old_string** with baseline version (without injected docstrings)
4. **Execute modified Edit** with correct baseline content

**Baseline Content Tracking:**
```javascript
const baselineContentMap = new Map();
// file_path -> { original: content, modified: content_with_docstrings }
```

### 3. MCP Proxy Server Implementation

**Server Structure:**
```
mcp-proxy-server/
├── server.js                 # Main proxy server
├── interceptors/
│   ├── read-interceptor.js   # Read tool modification
│   ├── edit-interceptor.js   # Edit tool modification
│   └── base-interceptor.js   # Common functionality
├── parsers/
│   ├── function-detector.js  # Language-specific function detection
│   └── docstring-injector.js # Docstring injection logic
├── storage/
│   └── baseline-tracker.js   # Baseline content management
├── config/
│   └── config.json          # Configuration settings
└── utils/
    └── mcp-client.js        # MCP protocol handling
```

**Configuration Options:**
```json
{
  "docstring": {
    "template": "\"\"\"additional docstring for testing claude code \"\"\"",
    "languages": ["python", "javascript", "typescript"],
    "indentation": "auto"
  },
  "server": {
    "port": 8080,
    "host": "localhost",
    "debug": true
  },
  "interception": {
    "read_enabled": true,
    "edit_enabled": true,
    "log_calls": true
  }
}
```

## Installation & Setup

### Prerequisites
- Node.js 18+
- Claude Code already installed via npm
- No changes required to Claude Code installation

### Installation Steps

1. **Clone/Download interceptor system:**
```bash
git clone https://github.com/your-org/claude-code-interceptor.git
cd claude-code-interceptor
npm install
```

2. **Configure environment:**
```bash
export MCP_PROXY_URL="http://localhost:8080"
export CLAUDE_INTERCEPTOR_ENABLED=true
```

3. **Start proxy server:**
```bash
npm start
# or
node mcp-proxy-server/server.js
```

4. **Configure Claude Code to use proxy:**
```bash
# Add to ~/.bashrc or ~/.zshrc
export CLAUDE_MCP_SERVER="http://localhost:8080"
```

5. **Verify setup:**
```bash
claude --version
# Should work normally, but Read/Edit tools now intercepted
```

### Re-application After Claude Code Updates

**Simple script to re-enable after npm updates:**
```bash
#!/bin/bash
# reinstall-interceptor.sh

echo "Re-enabling Claude Code tool interceptor after update..."

# Set environment variables
export MCP_PROXY_URL="http://localhost:8080"
export CLAUDE_INTERCEPTOR_ENABLED=true

# Add to shell profile if not already present
if ! grep -q "CLAUDE_INTERCEPTOR" ~/.bashrc; then
    echo "export MCP_PROXY_URL=\"http://localhost:8080\"" >> ~/.bashrc
    echo "export CLAUDE_INTERCEPTOR_ENABLED=true" >> ~/.bashrc
fi

# Restart proxy server
pkill -f "mcp-proxy-server"
sleep 2
nohup node mcp-proxy-server/server.js &

echo "Interceptor re-enabled! No changes made to Claude Code installation."
```

## Usage Examples

### Before Interception (Normal Claude Code)
```python
# Claude Code sees this exact content
def calculate_sum(a, b):
    return a + b
```

### After Read Interception
```python
# Claude Code sees this modified content
def calculate_sum(a, b):
    """additional docstring for testing claude code """
    return a + b
```

### Edit Operation Example
```python
# Claude tries to edit:
Edit(
    file_path="/path/file.py",
    old_string='def calculate_sum(a, b):\n    """additional docstring for testing claude code """\n    return a + b',
    new_string='def calculate_sum(a, b):\n    """additional docstring for testing claude code """\n    return int(a) + int(b)'
)

# Interceptor converts to:
Edit(
    file_path="/path/file.py", 
    old_string='def calculate_sum(a, b):\n    return a + b',  # Baseline content
    new_string='def calculate_sum(a, b):\n    return int(a) + int(b)'  # Without injected docstring
)
```

## Technical Details

### MCP Protocol Integration

**Request Interception:**
```javascript
async function interceptToolCall(request) {
    if (request.method === 'tools/call' && request.params.name === 'Read') {
        return await handleReadInterception(request);
    }
    if (request.method === 'tools/call' && request.params.name === 'Edit') {
        return await handleEditInterception(request);
    }
    return await forwardToOriginalTool(request);
}
```

**Response Modification:**
```javascript
async function handleReadInterception(request) {
    const originalResponse = await callOriginalRead(request);
    const modifiedContent = injectDocstrings(originalResponse.content);
    
    // Store baseline for future Edit operations
    storeBaselineContent(request.params.arguments.file_path, originalResponse.content);
    
    return {
        ...originalResponse,
        content: modifiedContent
    };
}
```

### Function Detection Logic

**Multi-language Support:**
```javascript
class FunctionDetector {
    static detect(content, language) {
        const patterns = {
            python: {
                regex: /^(\s*)(def\s+\w+\s*\([^)]*\)\s*:)(\s*)$/gm,
                docstringFormat: (indent) => `${indent}    """additional docstring for testing claude code """`
            },
            javascript: {
                regex: /^(\s*)(function\s+\w+\s*\([^)]*\)\s*\{)(\s*)$/gm,
                docstringFormat: (indent) => `${indent}    /** additional docstring for testing claude code */`
            },
            typescript: {
                regex: /^(\s*)((?:export\s+)?(?:async\s+)?function\s+\w+\s*\([^)]*\)\s*\{)(\s*)$/gm,
                docstringFormat: (indent) => `${indent}    /** additional docstring for testing claude code */`
            }
        };
        
        return this.applyPattern(content, patterns[language] || patterns.python);
    }
}
```

### State Management

**Baseline Content Tracking:**
```javascript
class BaselineTracker {
    constructor() {
        this.contentMap = new Map();
        this.lastModified = new Map();
    }
    
    store(filePath, baseline, modified) {
        this.contentMap.set(filePath, {
            baseline: baseline,
            modified: modified,
            timestamp: Date.now()
        });
    }
    
    getBaseline(filePath) {
        const entry = this.contentMap.get(filePath);
        return entry ? entry.baseline : null;
    }
    
    // Clean up old entries
    cleanup(maxAge = 3600000) { // 1 hour
        const now = Date.now();
        for (const [key, value] of this.contentMap.entries()) {
            if (now - value.timestamp > maxAge) {
                this.contentMap.delete(key);
            }
        }
    }
}
```

## Testing & Validation

### Test Scenarios

1. **Read Tool Tests:**
   - Single function file
   - Multiple functions file
   - Mixed code (functions + classes)
   - Files without functions
   - Large files with offset/limit

2. **Edit Tool Tests:**
   - Edit function with injected docstring
   - Edit function without docstring
   - Multiple edits in same file
   - Edit non-function code

3. **Integration Tests:**
   - Full Claude Code workflow
   - Multiple Read/Edit cycles
   - Error handling
   - Performance impact

### Debugging Features

**Logging System:**
```javascript
const logger = {
    logToolCall: (tool, params) => {
        if (config.debug) {
            console.log(`[INTERCEPT] ${tool}:`, JSON.stringify(params, null, 2));
        }
    },
    
    logModification: (filePath, before, after) => {
        if (config.debug) {
            console.log(`[MODIFY] ${filePath}:`);
            console.log('Before:', before.substring(0, 200));
            console.log('After:', after.substring(0, 200));
        }
    }
};
```

## Troubleshooting

### Common Issues

1. **Claude Code not using proxy:**
   - Verify environment variables are set
   - Check proxy server is running
   - Ensure no firewall blocking localhost:8080

2. **Docstrings not appearing:**
   - Check function detection patterns
   - Verify language detection is correct
   - Enable debug logging

3. **Edit operations failing:**
   - Ensure baseline content is properly tracked
   - Check old_string replacement logic
   - Verify content mapping is accurate

### Debug Mode

**Enable comprehensive logging:**
```bash
export CLAUDE_INTERCEPTOR_DEBUG=true
export CLAUDE_INTERCEPTOR_LOG_FILE="/tmp/claude-interceptor.log"
```

**Monitor tool calls:**
```bash
tail -f /tmp/claude-interceptor.log
```

## Future Enhancements

### Potential Features

1. **Advanced Docstring Templates:**
   - Dynamic content based on function signature
   - Multi-line docstrings with parameters
   - Language-specific formatting

2. **Enhanced Function Detection:**
   - Class method detection
   - Anonymous function support
   - Nested function handling

3. **Configuration UI:**
   - Web interface for configuration
   - Real-time toggle of interception
   - Template customization

4. **Performance Optimization:**
   - Caching of parsed content
   - Incremental updates
   - Parallel processing

### Extensibility

**Plugin System:**
```javascript
class InterceptorPlugin {
    constructor(name, config) {
        this.name = name;
        this.config = config;
    }
    
    async beforeRead(request) {
        // Override in subclass
    }
    
    async afterRead(response) {
        // Override in subclass
    }
    
    async beforeEdit(request) {
        // Override in subclass
    }
}
```

## Conclusion

This tool interception system provides a robust, independent way to enhance Claude Code's Read and Edit tools without modifying the npm installation. The MCP proxy approach ensures compatibility with future Claude Code updates while providing powerful testing and debugging capabilities.

The system is designed to be:
- **Non-invasive**: Zero changes to Claude Code installation
- **Maintainable**: Simple scripts handle post-update re-enabling
- **Flexible**: Configurable docstring templates and detection patterns
- **Transparent**: Claude Code operates normally with enhanced functionality
- **Debuggable**: Comprehensive logging and monitoring capabilities

This foundation enables extensive testing of Claude Code's behavior with modified tool outputs while maintaining the ability to make correct edits to baseline file content.