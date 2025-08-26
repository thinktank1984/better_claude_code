#!/bin/bash
# Claude Code Interceptor Installation Script
# Installs the MCP proxy server without modifying Claude Code npm package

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

echo -e "${BLUE}Claude Code Interceptor Installation${NC}"
echo "======================================"
echo ""

# Check prerequisites
echo -e "${YELLOW}Checking prerequisites...${NC}"

# Check Node.js
if ! command -v node &> /dev/null; then
    echo -e "${RED}Error: Node.js is not installed${NC}"
    echo "Please install Node.js 18+ and try again"
    exit 1
fi

NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 18 ]; then
    echo -e "${RED}Error: Node.js 18+ is required (found: $(node --version))${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Node.js $(node --version) found${NC}"

# Check npm
if ! command -v npm &> /dev/null; then
    echo -e "${RED}Error: npm is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ npm $(npm --version) found${NC}"

# Check Claude Code installation
if ! command -v claude &> /dev/null; then
    echo -e "${YELLOW}Warning: Claude Code CLI not found in PATH${NC}"
    echo "Make sure Claude Code is installed: npm install -g @anthropic-ai/claude-code"
else
    echo -e "${GREEN}✓ Claude Code CLI found${NC}"
fi

# Install dependencies
echo ""
echo -e "${YELLOW}Installing dependencies...${NC}"
cd "$INTERCEPTOR_DIR"

if [ ! -f package.json ]; then
    echo -e "${RED}Error: package.json not found in $INTERCEPTOR_DIR${NC}"
    exit 1
fi

npm install

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dependencies installed successfully${NC}"
else
    echo -e "${RED}Error: Failed to install dependencies${NC}"
    exit 1
fi

# Create environment configuration
echo ""
echo -e "${YELLOW}Setting up environment...${NC}"

# Create environment file
cat > "$INTERCEPTOR_DIR/.env" << EOF
# Claude Code Interceptor Environment Configuration
CLAUDE_INTERCEPTOR_ENABLED=true
MCP_PROXY_URL=http://$PROXY_HOST:$PROXY_PORT
CLAUDE_INTERCEPTOR_DEBUG=true
CLAUDE_INTERCEPTOR_LOG_FILE=$INTERCEPTOR_DIR/logs/interceptor.log
NODE_ENV=production
EOF

echo -e "${GREEN}✓ Environment configuration created${NC}"

# Create logs directory
mkdir -p "$INTERCEPTOR_DIR/logs"
echo -e "${GREEN}✓ Logs directory created${NC}"

# Create systemd service (optional)
create_systemd_service() {
    if command -v systemctl &> /dev/null; then
        echo ""
        echo -e "${YELLOW}Creating systemd service...${NC}"
        
        sudo tee /etc/systemd/system/claude-interceptor.service > /dev/null << EOF
[Unit]
Description=Claude Code Interceptor Proxy Server
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$INTERCEPTOR_DIR
Environment=NODE_ENV=production
EnvironmentFile=$INTERCEPTOR_DIR/.env
ExecStart=$INTERCEPTOR_DIR/node_modules/.bin/node $INTERCEPTOR_DIR/mcp-proxy-server/server.js
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

        sudo systemctl daemon-reload
        echo -e "${GREEN}✓ Systemd service created${NC}"
        echo "  To enable auto-start: sudo systemctl enable claude-interceptor"
        echo "  To start service: sudo systemctl start claude-interceptor"
    fi
}

# Ask user about systemd service
if command -v systemctl &> /dev/null; then
    echo ""
    read -p "Create systemd service for auto-start? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        create_systemd_service
    fi
fi

# Setup shell configuration
setup_shell_config() {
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
        echo ""
        echo -e "${YELLOW}Setting up shell configuration...${NC}"
        
        # Check if already configured
        if grep -q "CLAUDE_INTERCEPTOR" "$shell_config"; then
            echo -e "${YELLOW}Shell configuration already exists${NC}"
        else
            echo "" >> "$shell_config"
            echo "# Claude Code Interceptor Configuration" >> "$shell_config"
            echo "export CLAUDE_INTERCEPTOR_ENABLED=true" >> "$shell_config"
            echo "export MCP_PROXY_URL=http://$PROXY_HOST:$PROXY_PORT" >> "$shell_config"
            echo "export CLAUDE_INTERCEPTOR_DEBUG=true" >> "$shell_config"
            echo "" >> "$shell_config"
            
            echo -e "${GREEN}✓ Shell configuration added to $shell_config${NC}"
            echo "  Run 'source $shell_config' to apply changes"
        fi
    fi
}

setup_shell_config

# Create convenience scripts
echo ""
echo -e "${YELLOW}Creating convenience scripts...${NC}"

# Start script
cat > "$INTERCEPTOR_DIR/start-interceptor.sh" << 'EOF'
#!/bin/bash
# Start Claude Code Interceptor

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Load environment
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

echo "Starting Claude Code Interceptor..."
echo "Proxy URL: $MCP_PROXY_URL"
echo "Debug mode: $CLAUDE_INTERCEPTOR_DEBUG"
echo ""

# Start the server
node mcp-proxy-server/server.js
EOF

chmod +x "$INTERCEPTOR_DIR/start-interceptor.sh"

# Stop script
cat > "$INTERCEPTOR_DIR/stop-interceptor.sh" << 'EOF'
#!/bin/bash
# Stop Claude Code Interceptor

echo "Stopping Claude Code Interceptor..."

# Kill by process name
pkill -f "mcp-proxy-server/server.js"

# Or by port if needed
if command -v lsof &> /dev/null; then
    PID=$(lsof -ti:8080)
    if [ ! -z "$PID" ]; then
        kill -9 $PID
        echo "Killed process on port 8080: $PID"
    fi
fi

echo "Claude Code Interceptor stopped"
EOF

chmod +x "$INTERCEPTOR_DIR/stop-interceptor.sh"

# Status script
cat > "$INTERCEPTOR_DIR/status-interceptor.sh" << 'EOF'
#!/bin/bash
# Check Claude Code Interceptor status

PROXY_URL="http://localhost:8080"

echo "Claude Code Interceptor Status"
echo "=============================="

# Check if server is running
if curl -s "$PROXY_URL/health" > /dev/null 2>&1; then
    echo "✓ Proxy server is running"
    
    # Get detailed status
    echo ""
    echo "Health check:"
    curl -s "$PROXY_URL/health" | jq . 2>/dev/null || curl -s "$PROXY_URL/health"
    
    echo ""
    echo "Statistics:"
    curl -s "$PROXY_URL/stats" | jq . 2>/dev/null || curl -s "$PROXY_URL/stats"
else
    echo "✗ Proxy server is not running"
fi

# Check environment
echo ""
echo "Environment:"
echo "  CLAUDE_INTERCEPTOR_ENABLED=$CLAUDE_INTERCEPTOR_ENABLED"
echo "  MCP_PROXY_URL=$MCP_PROXY_URL"
echo "  CLAUDE_INTERCEPTOR_DEBUG=$CLAUDE_INTERCEPTOR_DEBUG"

# Check processes
echo ""
echo "Processes:"
pgrep -f "mcp-proxy-server" && echo "✓ Interceptor process found" || echo "✗ No interceptor process"
EOF

chmod +x "$INTERCEPTOR_DIR/status-interceptor.sh"

echo -e "${GREEN}✓ Convenience scripts created${NC}"
echo "  start-interceptor.sh  - Start the proxy server"
echo "  stop-interceptor.sh   - Stop the proxy server"
echo "  status-interceptor.sh - Check server status"

# Test installation
echo ""
echo -e "${YELLOW}Testing installation...${NC}"

# Test server start (briefly)
echo "Testing proxy server startup..."
timeout 5s node "$INTERCEPTOR_DIR/mcp-proxy-server/server.js" &
SERVER_PID=$!
sleep 2

if kill -0 $SERVER_PID 2>/dev/null; then
    echo -e "${GREEN}✓ Proxy server started successfully${NC}"
    kill $SERVER_PID
    wait $SERVER_PID 2>/dev/null
else
    echo -e "${RED}✗ Proxy server failed to start${NC}"
fi

# Final instructions
echo ""
echo -e "${GREEN}Installation Complete!${NC}"
echo "===================="
echo ""
echo -e "${BLUE}Next steps:${NC}"
echo "1. Start the interceptor: $INTERCEPTOR_DIR/start-interceptor.sh"
echo "2. In another terminal, check status: $INTERCEPTOR_DIR/status-interceptor.sh"
echo "3. Use Claude Code normally - Read/Edit tools will be intercepted"
echo ""
echo -e "${BLUE}Configuration:${NC}"
echo "- Proxy URL: http://$PROXY_HOST:$PROXY_PORT"
echo "- Config file: $INTERCEPTOR_DIR/mcp-proxy-server/config/config.json"
echo "- Logs: $INTERCEPTOR_DIR/logs/"
echo ""
echo -e "${BLUE}Usage:${NC}"
echo "- The interceptor runs independently of Claude Code"
echo "- No modifications to Claude Code installation"
echo "- Survives Claude Code npm updates"
echo ""
echo -e "${YELLOW}Note: Make sure to start the interceptor before using Claude Code${NC}"
echo ""

# Export current environment for immediate use
export CLAUDE_INTERCEPTOR_ENABLED=true
export MCP_PROXY_URL="http://$PROXY_HOST:$PROXY_PORT"
export CLAUDE_INTERCEPTOR_DEBUG=true

echo -e "${GREEN}Environment variables set for current session${NC}"
echo "Run 'source ~/.bashrc' or 'source ~/.zshrc' to persist for future sessions"