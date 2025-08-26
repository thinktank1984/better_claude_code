#!/bin/bash
# Claude Code Interceptor Re-installation Script
# Re-enables interceptor after Claude Code npm updates

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
INTERCEPTOR_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROXY_PORT=8080
PROXY_HOST="localhost"

echo -e "${BLUE}Claude Code Interceptor Re-installation${NC}"
echo "======================================="
echo ""
echo "This script re-enables the Claude Code interceptor after npm updates."
echo "No changes will be made to the Claude Code installation."
echo ""

# Check if interceptor directory exists
if [ ! -d "$INTERCEPTOR_DIR" ]; then
    echo -e "${RED}Error: Interceptor directory not found: $INTERCEPTOR_DIR${NC}"
    echo "Please run the initial installation script first."
    exit 1
fi

# Check Claude Code installation
echo -e "${YELLOW}Checking Claude Code installation...${NC}"

if ! command -v claude &> /dev/null; then
    echo -e "${RED}Error: Claude Code CLI not found${NC}"
    echo "Please ensure Claude Code is installed: npm install -g @anthropic-ai/claude-code"
    exit 1
fi

CLAUDE_VERSION=$(claude --version 2>/dev/null || echo "unknown")
echo -e "${GREEN}✓ Claude Code found (version: $CLAUDE_VERSION)${NC}"

# Check if interceptor is currently running
echo ""
echo -e "${YELLOW}Checking interceptor status...${NC}"

if curl -s "http://$PROXY_HOST:$PROXY_PORT/health" > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Interceptor is already running${NC}"
    INTERCEPTOR_RUNNING=true
else
    echo -e "${YELLOW}Interceptor is not running${NC}"
    INTERCEPTOR_RUNNING=false
fi

# Update dependencies if needed
echo ""
echo -e "${YELLOW}Updating interceptor dependencies...${NC}"
cd "$INTERCEPTOR_DIR"

# Check if package.json exists
if [ ! -f package.json ]; then
    echo -e "${RED}Error: package.json not found in interceptor directory${NC}"
    exit 1
fi

# Update npm dependencies
npm update
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dependencies updated successfully${NC}"
else
    echo -e "${YELLOW}Warning: Some dependencies failed to update${NC}"
fi

# Verify environment configuration
echo ""
echo -e "${YELLOW}Verifying environment configuration...${NC}"

# Check .env file
if [ -f "$INTERCEPTOR_DIR/.env" ]; then
    echo -e "${GREEN}✓ Environment file found${NC}"
else
    echo -e "${YELLOW}Creating missing environment file...${NC}"
    cat > "$INTERCEPTOR_DIR/.env" << EOF
# Claude Code Interceptor Environment Configuration
CLAUDE_INTERCEPTOR_ENABLED=true
MCP_PROXY_URL=http://$PROXY_HOST:$PROXY_PORT
CLAUDE_INTERCEPTOR_DEBUG=true
CLAUDE_INTERCEPTOR_LOG_FILE=$INTERCEPTOR_DIR/logs/interceptor.log
NODE_ENV=production
EOF
    echo -e "${GREEN}✓ Environment file created${NC}"
fi

# Check logs directory
mkdir -p "$INTERCEPTOR_DIR/logs"

# Update shell configuration if needed
update_shell_config() {
    local shell_config=""
    
    # Detect shell and config file
    if [ -n "$ZSH_VERSION" ]; then
        shell_config="$HOME/.zshrc"
    elif [ -n "$BASH_VERSION" ]; then
        if [ -f "$HOME/.bashrc" ]; then
            shell_config="$HOME/.bashrc"
        elif [ -f "$HOME/.bash_profile" ]; then
            shell_config="$HOME/.bash_profile"
        fi
    fi

    if [ -n "$shell_config" ] && [ -f "$shell_config" ]; then
        if grep -q "CLAUDE_INTERCEPTOR" "$shell_config"; then
            echo -e "${GREEN}✓ Shell configuration already present${NC}"
        else
            echo -e "${YELLOW}Adding shell configuration...${NC}"
            echo "" >> "$shell_config"
            echo "# Claude Code Interceptor Configuration" >> "$shell_config"
            echo "export CLAUDE_INTERCEPTOR_ENABLED=true" >> "$shell_config"
            echo "export MCP_PROXY_URL=http://$PROXY_HOST:$PROXY_PORT" >> "$shell_config"
            echo "export CLAUDE_INTERCEPTOR_DEBUG=true" >> "$shell_config"
            echo "" >> "$shell_config"
            echo -e "${GREEN}✓ Shell configuration added${NC}"
        fi
    fi
}

update_shell_config

# Test interceptor functionality
echo ""
echo -e "${YELLOW}Testing interceptor functionality...${NC}"

# Stop existing interceptor if running
if [ "$INTERCEPTOR_RUNNING" = true ]; then
    echo "Stopping existing interceptor..."
    "$INTERCEPTOR_DIR/stop-interceptor.sh" > /dev/null 2>&1 || true
    sleep 2
fi

# Start interceptor for testing
echo "Starting interceptor for testing..."
timeout 10s node "$INTERCEPTOR_DIR/mcp-proxy-server/server.js" &
SERVER_PID=$!
sleep 3

# Test health endpoint
if curl -s "http://$PROXY_HOST:$PROXY_PORT/health" > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Interceptor started successfully${NC}"
    
    # Get status info
    HEALTH_INFO=$(curl -s "http://$PROXY_HOST:$PROXY_PORT/health" | grep -o '"status":"[^"]*"' | cut -d'"' -f4)
    echo -e "${GREEN}✓ Health status: $HEALTH_INFO${NC}"
    
    TEST_SUCCESS=true
else
    echo -e "${RED}✗ Interceptor failed to start${NC}"
    TEST_SUCCESS=false
fi

# Stop test server
if kill -0 $SERVER_PID 2>/dev/null; then
    kill $SERVER_PID
    wait $SERVER_PID 2>/dev/null || true
fi

# Check for any configuration issues
echo ""
echo -e "${YELLOW}Checking configuration...${NC}"

# Verify config file
if [ -f "$INTERCEPTOR_DIR/mcp-proxy-server/config/config.json" ]; then
    echo -e "${GREEN}✓ Configuration file found${NC}"
    
    # Validate JSON
    if node -e "JSON.parse(require('fs').readFileSync('$INTERCEPTOR_DIR/mcp-proxy-server/config/config.json', 'utf8'))" 2>/dev/null; then
        echo -e "${GREEN}✓ Configuration file is valid JSON${NC}"
    else
        echo -e "${RED}✗ Configuration file has invalid JSON${NC}"
        echo "Please check: $INTERCEPTOR_DIR/mcp-proxy-server/config/config.json"
    fi
else
    echo -e "${RED}✗ Configuration file missing${NC}"
fi

# Check for npm package conflicts
echo ""
echo -e "${YELLOW}Checking for conflicts...${NC}"

# Check if Claude Code was modified
CLAUDE_PACKAGE_PATH=$(npm root -g)/@anthropic-ai/claude-code
if [ -d "$CLAUDE_PACKAGE_PATH" ]; then
    echo -e "${GREEN}✓ Claude Code package found at: $CLAUDE_PACKAGE_PATH${NC}"
    echo -e "${GREEN}✓ No modifications needed to Claude Code package${NC}"
else
    echo -e "${YELLOW}Warning: Claude Code package directory not found${NC}"
    echo "This is normal if Claude Code is installed differently"
fi

# Export environment variables for current session
export CLAUDE_INTERCEPTOR_ENABLED=true
export MCP_PROXY_URL="http://$PROXY_HOST:$PROXY_PORT"
export CLAUDE_INTERCEPTOR_DEBUG=true

# Final status
echo ""
if [ "$TEST_SUCCESS" = true ]; then
    echo -e "${GREEN}Re-installation Complete!${NC}"
    echo "========================"
    echo ""
    echo -e "${BLUE}Status:${NC}"
    echo "✓ Interceptor dependencies updated"
    echo "✓ Environment configuration verified"
    echo "✓ Functionality test passed"
    echo "✓ No Claude Code package modifications required"
    echo ""
    echo -e "${BLUE}Next steps:${NC}"
    echo "1. Start the interceptor: $INTERCEPTOR_DIR/start-interceptor.sh"
    echo "2. Use Claude Code normally - interception will be active"
    echo ""
    echo -e "${BLUE}Convenience commands:${NC}"
    echo "- Start: $INTERCEPTOR_DIR/start-interceptor.sh"
    echo "- Stop:  $INTERCEPTOR_DIR/stop-interceptor.sh"
    echo "- Status: $INTERCEPTOR_DIR/status-interceptor.sh"
else
    echo -e "${RED}Re-installation Issues Detected${NC}"
    echo "==============================="
    echo ""
    echo -e "${YELLOW}The interceptor may not function correctly.${NC}"
    echo "Please check the error messages above and:"
    echo ""
    echo "1. Verify Node.js and npm are working correctly"
    echo "2. Check that all dependencies installed successfully"
    echo "3. Review the configuration file for syntax errors"
    echo "4. Try running the initial installation script again"
    echo ""
    echo "For debugging, check logs in: $INTERCEPTOR_DIR/logs/"
fi

echo ""
echo -e "${BLUE}Configuration:${NC}"
echo "- Proxy URL: http://$PROXY_HOST:$PROXY_PORT"
echo "- Config: $INTERCEPTOR_DIR/mcp-proxy-server/config/config.json"
echo "- Logs: $INTERCEPTOR_DIR/logs/"
echo ""
echo -e "${GREEN}Environment variables set for current session${NC}"
echo "Restart your terminal or run 'source ~/.bashrc' for persistence"