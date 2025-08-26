/**
 * MCP Proxy Server for Claude Code Tool Interception
 * Intercepts Read and Edit tool calls to inject test docstrings and manage baseline content
 */

const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');
const fs = require('fs').promises;
const path = require('path');

// Import our interceptors and utilities
const ReadInterceptor = require('./interceptors/read-interceptor');
const EditInterceptor = require('./interceptors/edit-interceptor');
const BaselineTracker = require('./storage/baseline-tracker');

class MCPProxyServer {
    constructor(configPath = null) {
        this.configPath = configPath || path.join(__dirname, 'config', 'config.json');
        this.config = null;
        this.app = express();
        this.server = null;
        
        // Core components
        this.baselineTracker = null;
        this.readInterceptor = null;
        this.editInterceptor = null;
        
        // Statistics
        this.stats = {
            startTime: Date.now(),
            totalRequests: 0,
            interceptedReads: 0,
            interceptedEdits: 0,
            errors: 0
        };
    }

    /**
     * Load configuration from file
     */
    async loadConfig() {
        try {
            const configData = await fs.readFile(this.configPath, 'utf8');
            this.config = JSON.parse(configData);
            console.log('[MCPProxy] Configuration loaded successfully');
            return this.config;
        } catch (error) {
            console.error('[MCPProxy] Failed to load config:', error.message);
            // Use default config
            this.config = this.getDefaultConfig();
            return this.config;
        }
    }

    /**
     * Get default configuration
     */
    getDefaultConfig() {
        return {
            docstring: {
                template: '"""additional docstring for testing claude code """',
                languages: ['python', 'javascript', 'typescript'],
                preserve_existing: true
            },
            server: {
                port: 8080,
                host: 'localhost',
                debug: true,
                cors_enabled: true
            },
            interception: {
                read_enabled: true,
                edit_enabled: true,
                log_calls: true,
                log_modifications: true
            },
            mcp: {
                timeout: 30000,
                retry_attempts: 3
            },
            storage: {
                cleanup_interval: 3600000,
                max_entries: 1000,
                max_age: 7200000
            }
        };
    }

    /**
     * Initialize all components
     */
    async initialize() {
        // Load configuration
        await this.loadConfig();

        // Initialize baseline tracker
        this.baselineTracker = new BaselineTracker({
            ...this.config.storage,
            debug: this.config.server.debug
        });

        // Initialize interceptors
        this.readInterceptor = new ReadInterceptor(this.config, this.baselineTracker);
        this.editInterceptor = new EditInterceptor(this.config, this.baselineTracker);

        // Setup Express app
        this.setupExpress();

        console.log('[MCPProxy] Initialization complete');
    }

    /**
     * Setup Express application and middleware
     */
    setupExpress() {
        // CORS
        if (this.config.server.cors_enabled) {
            this.app.use(cors());
        }

        // Body parsing
        this.app.use(bodyParser.json({ limit: '10mb' }));
        this.app.use(bodyParser.urlencoded({ extended: true, limit: '10mb' }));

        // Request logging
        if (this.config.server.debug) {
            this.app.use((req, res, next) => {
                console.log(`[MCPProxy] ${req.method} ${req.path}`);
                this.stats.totalRequests++;
                next();
            });
        }

        // Routes
        this.setupRoutes();

        // Error handling
        this.app.use((error, req, res, next) => {
            console.error('[MCPProxy] Unhandled error:', error);
            this.stats.errors++;
            res.status(500).json({ error: 'Internal server error' });
        });
    }

    /**
     * Setup API routes
     */
    setupRoutes() {
        // Health check
        this.app.get('/health', (req, res) => {
            res.json({
                status: 'healthy',
                uptime: Date.now() - this.stats.startTime,
                config: {
                    readInterception: this.readInterceptor.enabled,
                    editInterception: this.editInterceptor.enabled
                }
            });
        });

        // Statistics
        this.app.get('/stats', (req, res) => {
            res.json({
                ...this.stats,
                readInterceptor: this.readInterceptor.getStats(),
                editInterceptor: this.editInterceptor.getStats(),
                baselineTracker: this.baselineTracker.getStats()
            });
        });

        // Configuration
        this.app.get('/config', (req, res) => {
            res.json(this.config);
        });

        this.app.post('/config', async (req, res) => {
            try {
                this.config = { ...this.config, ...req.body };
                await fs.writeFile(this.configPath, JSON.stringify(this.config, null, 2));
                
                // Update interceptor settings
                this.readInterceptor.setEnabled(this.config.interception?.read_enabled !== false);
                this.editInterceptor.setEnabled(this.config.interception?.edit_enabled !== false);
                
                res.json({ success: true, config: this.config });
            } catch (error) {
                res.status(500).json({ error: error.message });
            }
        });

        // Tool interception endpoints
        this.app.post('/tools/call', async (req, res) => {
            await this.handleToolCall(req, res);
        });

        // MCP protocol endpoints
        this.app.post('/mcp/tools/call', async (req, res) => {
            await this.handleMCPToolCall(req, res);
        });

        // Debug endpoints
        this.app.get('/debug/baseline/:filePath(*)', (req, res) => {
            const filePath = req.params.filePath;
            const info = this.baselineTracker.getInfo(filePath);
            if (info) {
                res.json({
                    filePath,
                    info,
                    baseline: this.baselineTracker.getBaseline(filePath),
                    modified: this.baselineTracker.getModified(filePath)
                });
            } else {
                res.status(404).json({ error: 'File not found in baseline tracker' });
            }
        });

        this.app.post('/debug/test-conversion', (req, res) => {
            const { filePath, oldString, newString } = req.body;
            if (!filePath || !oldString || !newString) {
                return res.status(400).json({ error: 'Missing required parameters' });
            }
            
            const result = this.editInterceptor.testConversion(filePath, oldString, newString);
            res.json(result);
        });

        // Cache management
        this.app.delete('/cache', (req, res) => {
            const cleared = this.baselineTracker.clear();
            res.json({ cleared });
        });

        this.app.delete('/cache/:filePath(*)', (req, res) => {
            const filePath = req.params.filePath;
            const removed = this.baselineTracker.remove(filePath);
            res.json({ removed, filePath });
        });
    }

    /**
     * Handle tool call interception
     */
    async handleToolCall(req, res) {
        try {
            const toolCall = req.body;
            
            if (!toolCall || !toolCall.name) {
                return res.status(400).json({ error: 'Invalid tool call format' });
            }

            if (this.config.server.debug) {
                console.log(`[MCPProxy] Handling tool call: ${toolCall.name}`);
            }

            // Create mock original tool for simulation
            const originalTool = {
                execute: async (args) => {
                    // This would normally call the real Claude Code tool
                    // For now, simulate the behavior
                    return await this.simulateOriginalTool(toolCall.name, args);
                }
            };

            let result;

            // Route to appropriate interceptor
            if (this.readInterceptor.shouldIntercept(toolCall)) {
                result = await this.readInterceptor.intercept(toolCall, originalTool);
                this.stats.interceptedReads++;
            } else if (this.editInterceptor.shouldIntercept(toolCall)) {
                result = await this.editInterceptor.intercept(toolCall, originalTool);
                this.stats.interceptedEdits++;
            } else {
                result = await originalTool.execute(toolCall.arguments);
            }

            res.json(result);

        } catch (error) {
            console.error('[MCPProxy] Tool call error:', error);
            this.stats.errors++;
            res.status(500).json({ error: error.message });
        }
    }

    /**
     * Handle MCP protocol tool calls
     */
    async handleMCPToolCall(req, res) {
        try {
            const mcpRequest = req.body;
            
            if (!mcpRequest.method || mcpRequest.method !== 'tools/call') {
                return res.status(400).json({ 
                    error: 'Invalid MCP request',
                    id: mcpRequest.id 
                });
            }

            const toolCall = {
                name: mcpRequest.params?.name,
                arguments: mcpRequest.params?.arguments
            };

            const result = await this.handleToolCall({ body: toolCall }, { 
                json: (data) => data 
            });

            res.json({
                jsonrpc: '2.0',
                id: mcpRequest.id,
                result: result
            });

        } catch (error) {
            console.error('[MCPProxy] MCP tool call error:', error);
            this.stats.errors++;
            res.json({
                jsonrpc: '2.0',
                id: req.body.id,
                error: {
                    code: -32603,
                    message: 'Internal error',
                    data: error.message
                }
            });
        }
    }

    /**
     * Simulate original tool behavior for testing
     */
    async simulateOriginalTool(toolName, args) {
        switch (toolName.toLowerCase()) {
            case 'read':
            case 'fileread':
                return await this.simulateReadTool(args);
            
            case 'edit':
            case 'fileedit':
                return await this.simulateEditTool(args);
            
            default:
                throw new Error(`Unsupported tool: ${toolName}`);
        }
    }

    /**
     * Simulate Read tool behavior
     */
    async simulateReadTool(args) {
        const filePath = args.file_path || args.path;
        if (!filePath) {
            throw new Error('No file path provided');
        }

        try {
            let content = await fs.readFile(filePath, 'utf8');
            
            // Apply offset and limit if specified
            if (args.offset || args.limit) {
                const lines = content.split('\n');
                const start = args.offset || 0;
                const end = args.limit ? start + args.limit : lines.length;
                content = lines.slice(start, end).join('\n');
            }

            return content;
        } catch (error) {
            throw new Error(`Failed to read file: ${error.message}`);
        }
    }

    /**
     * Simulate Edit tool behavior
     */
    async simulateEditTool(args) {
        const filePath = args.file_path || args.path;
        const oldString = args.old_string || args.search;
        const newString = args.new_string || args.replace;
        const replaceAll = args.replace_all || false;

        if (!filePath || !oldString || newString === undefined) {
            throw new Error('Missing required edit parameters');
        }

        try {
            let content = await fs.readFile(filePath, 'utf8');
            
            if (replaceAll) {
                content = content.replaceAll(oldString, newString);
            } else {
                content = content.replace(oldString, newString);
            }
            
            await fs.writeFile(filePath, content, 'utf8');
            
            return { success: true, message: 'File edited successfully' };
        } catch (error) {
            throw new Error(`Failed to edit file: ${error.message}`);
        }
    }

    /**
     * Start the proxy server
     */
    async start() {
        await this.initialize();
        
        const { host, port } = this.config.server;
        
        return new Promise((resolve, reject) => {
            this.server = this.app.listen(port, host, (error) => {
                if (error) {
                    reject(error);
                } else {
                    console.log(`[MCPProxy] Server started on http://${host}:${port}`);
                    console.log(`[MCPProxy] Read interception: ${this.readInterceptor.enabled ? 'ENABLED' : 'DISABLED'}`);
                    console.log(`[MCPProxy] Edit interception: ${this.editInterceptor.enabled ? 'ENABLED' : 'DISABLED'}`);
                    resolve();
                }
            });
        });
    }

    /**
     * Stop the proxy server
     */
    async stop() {
        return new Promise((resolve) => {
            if (this.server) {
                this.server.close(() => {
                    console.log('[MCPProxy] Server stopped');
                    resolve();
                });
            } else {
                resolve();
            }
        });
    }

    /**
     * Graceful shutdown
     */
    async shutdown() {
        console.log('[MCPProxy] Shutting down...');
        
        // Stop server
        await this.stop();
        
        // Cleanup resources
        if (this.baselineTracker) {
            this.baselineTracker.destroy();
        }
        
        console.log('[MCPProxy] Shutdown complete');
    }
}

// Handle graceful shutdown
process.on('SIGINT', async () => {
    if (global.proxyServer) {
        await global.proxyServer.shutdown();
    }
    process.exit(0);
});

process.on('SIGTERM', async () => {
    if (global.proxyServer) {
        await global.proxyServer.shutdown();
    }
    process.exit(0);
});

// Start server if this file is run directly
if (require.main === module) {
    const configPath = process.argv[2];
    global.proxyServer = new MCPProxyServer(configPath);
    
    global.proxyServer.start().catch((error) => {
        console.error('[MCPProxy] Failed to start server:', error);
        process.exit(1);
    });
}

module.exports = MCPProxyServer;