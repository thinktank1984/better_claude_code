# Claude Code Interceptor

An independent tool interception system that enhances Claude Code's Read and Edit tools without modifying the npm package installation.

## Overview

This system intercepts Claude Code tool calls to:
- **Read tools**: Inject test docstrings into function definitions
- **Edit tools**: Convert modified content back to baseline for proper editing

The interceptor runs as a standalone MCP proxy server that sits between Claude Code and the actual tools, providing transparent enhancement without any changes to the Claude Code installation.

## Features

- ✅ **Zero npm package modifications** - Completely independent
- ✅ **Survives updates** - No changes to Claude Code installation
- ✅ **Multi-language support** - Python, JavaScript, TypeScript, Java, Go, Rust
- ✅ **Configurable** - Customizable docstring templates and behavior
- ✅ **Debuggable** - Comprehensive logging and monitoring
- ✅ **Easy installation** - Automated setup scripts
- ✅ **Toggle-able** - Can enable/disable interception

## Quick Start

### 1. Installation

```bash
# Clone or download the interceptor
git clone <repository-url>
cd claude-code-interceptor

# Run installation script
chmod +x scripts/install.sh
./scripts/install.sh
```

### 2. Start the Interceptor

```bash
# Start the proxy server
./start-interceptor.sh
```

### 3. Use Claude Code Normally

```bash
# Claude Code will now use intercepted tools
claude
```

### 4. Check Status

```bash
# Check if interceptor is working
./status-interceptor.sh
```

## Architecture

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│ Claude Code │───▶│ MCP Proxy    │───▶│ Real Tools  │
│             │    │ Server       │    │ (Read/Edit) │
│             │◀───│ (Intercepts) │◀───│             │
└─────────────┘    └──────────────┘    └─────────────┘
```

## How It Works

### Read Tool Interception

**Before (Original file):**
```python
def calculate_sum(a, b):
    return a + b
```

**After (What Claude sees):**
```python
def calculate_sum(a, b):
    """additional docstring for testing claude code """
    return a + b
```

### Edit Tool Interception

**Claude tries to edit:**
```python
old_string = 'def calculate_sum(a, b):\n    """additional docstring for testing claude code """\n    return a + b'
new_string = 'def calculate_sum(a, b):\n    """additional docstring for testing claude code """\n    return int(a) + int(b)'
```

**Interceptor converts to:**
```python
old_string = 'def calculate_sum(a, b):\n    return a + b'  # Baseline content
new_string = 'def calculate_sum(a, b):\n    return int(a) + int(b)'  # Without injected docstring
```

## Configuration

Edit `mcp-proxy-server/config/config.json`:

```json
{
  "docstring": {
    "template": "\"\"\"additional docstring for testing claude code \"\"\"",
    "languages": ["python", "javascript", "typescript"],
    "preserve_existing": true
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

## API Endpoints

- `GET /health` - Health check
- `GET /stats` - Interception statistics  
- `GET /config` - Current configuration
- `POST /config` - Update configuration
- `POST /tools/call` - Tool call interception
- `GET /debug/baseline/:filePath` - Debug baseline content
- `DELETE /cache` - Clear all cached content

## Testing

### Run Integration Tests

```bash
cd tests
node integration-test.js
```

### Manual Testing

```bash
# Start interceptor
./start-interceptor.sh

# Test Read interception
curl -X POST http://localhost:8080/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Read",
    "arguments": {
      "file_path": "./tests/test-files/sample.py"
    }
  }'

# Check statistics  
curl http://localhost:8080/stats
```

## Troubleshooting

### Interceptor Not Starting

```bash
# Check if port is in use
lsof -i :8080

# Check logs
tail -f logs/interceptor.log

# Verify Node.js version
node --version  # Should be 18+
```

### Claude Code Not Using Interceptor

```bash
# Check environment variables
echo $CLAUDE_INTERCEPTOR_ENABLED
echo $MCP_PROXY_URL

# Verify interceptor is running
curl http://localhost:8080/health
```

### Edit Operations Failing

```bash
# Check baseline content tracking
curl http://localhost:8080/debug/baseline/path/to/file.py

# Test conversion logic
curl -X POST http://localhost:8080/debug/test-conversion \
  -H "Content-Type: application/json" \
  -d '{
    "filePath": "./test.py",
    "oldString": "modified content",
    "newString": "new content"
  }'
```

## Re-installation After Updates

When Claude Code is updated via npm:

```bash
# Re-enable interceptor (no Claude Code changes needed)
./scripts/reinstall-after-update.sh
```

This script:
- Updates interceptor dependencies
- Verifies configuration
- Re-sets environment variables
- Tests functionality
- **Does not modify Claude Code installation**

## Directory Structure

```
claude-code-interceptor/
├── mcp-proxy-server/           # Main proxy server
│   ├── server.js              # Express server
│   ├── interceptors/          # Read/Edit interceptors
│   ├── parsers/               # Function detection
│   ├── storage/               # Baseline content tracking
│   └── config/                # Configuration files
├── scripts/                   # Installation scripts
│   ├── install.sh            # Initial setup
│   └── reinstall-after-update.sh
├── tests/                     # Test files and integration tests
├── logs/                      # Log files
├── start-interceptor.sh       # Start proxy server
├── stop-interceptor.sh        # Stop proxy server
└── status-interceptor.sh      # Check status
```

## Development

### Adding Language Support

1. Edit `parsers/function-detector.js`
2. Add language patterns:

```javascript
newlang: {
    regex: /your-function-pattern/gm,
    docstringFormat: (indent) => `${indent}    // your comment format`,
    existingDocstring: /existing-docstring-pattern/m
}
```

### Custom Docstring Templates

Edit config.json:

```json
{
  "docstring": {
    "template": "\"\"\"Your custom template here\"\"\"",
    "languages": ["python"]
  }
}
```

### Debugging

Enable debug mode:

```bash
export CLAUDE_INTERCEPTOR_DEBUG=true
export CLAUDE_INTERCEPTOR_LOG_FILE=./debug.log
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review logs in `logs/` directory
3. Run the integration tests
4. Open an issue with detailed error information

## Changelog

### v1.0.0
- Initial release
- Read/Edit tool interception
- Multi-language function detection
- Baseline content tracking
- Configuration system
- Integration tests
- Installation scripts