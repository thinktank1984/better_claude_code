/**
 * Read Tool Interceptor
 * Intercepts Read tool calls and injects test docstrings into function definitions
 */

const FunctionDetector = require('../parsers/function-detector');
const BaselineTracker = require('../storage/baseline-tracker');

class ReadInterceptor {
    constructor(config, baselineTracker) {
        this.config = config;
        this.baselineTracker = baselineTracker;
        this.functionDetector = new FunctionDetector();
        this.enabled = config.interception?.read_enabled !== false;
        this.logCalls = config.interception?.log_calls !== false;
        this.logModifications = config.interception?.log_modifications !== false;
    }

    /**
     * Check if this tool call should be intercepted
     */
    shouldIntercept(toolCall) {
        if (!this.enabled) return false;
        
        return toolCall.name === 'Read' || 
               toolCall.name === 'FileRead' || 
               toolCall.name === 'read';
    }

    /**
     * Extract file path from tool arguments
     */
    extractFilePath(args) {
        return args.file_path || args.path || args.filePath;
    }

    /**
     * Extract read parameters (offset, limit)
     */
    extractReadParams(args) {
        return {
            offset: args.offset || 0,
            limit: args.limit || null
        };
    }

    /**
     * Check if file type should be processed for docstring injection
     */
    shouldProcessFile(filePath) {
        if (!filePath) return false;
        
        const supportedExtensions = [
            '.py', '.js', '.ts', '.tsx', '.jsx', 
            '.java', '.go', '.rs', '.c', '.cpp', '.h'
        ];
        
        return supportedExtensions.some(ext => filePath.toLowerCase().endsWith(ext));
    }

    /**
     * Execute the original Read tool call
     */
    async executeOriginalRead(toolCall, originalTool) {
        try {
            if (this.logCalls) {
                console.log(`[ReadInterceptor] Executing original Read: ${JSON.stringify(toolCall.arguments)}`);
            }
            
            return await originalTool.execute(toolCall.arguments);
        } catch (error) {
            console.error('[ReadInterceptor] Error executing original Read:', error);
            throw error;
        }
    }

    /**
     * Process and modify file content
     */
    processContent(content, filePath, readParams) {
        if (!content || typeof content !== 'string') {
            return content; // Return as-is if not a string
        }

        // If this is a partial read (with offset/limit), we need to be more careful
        // For now, only inject docstrings on full file reads
        if (readParams.offset > 0 || readParams.limit !== null) {
            if (this.logModifications) {
                console.log(`[ReadInterceptor] Skipping modification for partial read: ${filePath}`);
            }
            return content;
        }

        // Check if we already have this content stored
        if (this.baselineTracker.hasContent(filePath)) {
            const storedModified = this.baselineTracker.getModified(filePath);
            if (storedModified && this.contentMatches(content, this.baselineTracker.getBaseline(filePath))) {
                if (this.logModifications) {
                    console.log(`[ReadInterceptor] Returning cached modified content: ${filePath}`);
                }
                return storedModified;
            }
        }

        // Inject docstrings
        const modifiedContent = this.functionDetector.injectDocstrings(
            content, 
            filePath, 
            this.config.docstring?.preserve_existing !== false
        );

        // Store baseline and modified content if they're different
        if (modifiedContent !== content) {
            this.baselineTracker.store(filePath, content, modifiedContent);
            
            if (this.logModifications) {
                const functionsFound = this.functionDetector.findFunctions(
                    content, 
                    this.functionDetector.detectLanguage(filePath, content)
                ).length;
                console.log(`[ReadInterceptor] Modified ${filePath}: injected docstrings into ${functionsFound} functions`);
                console.log(`[ReadInterceptor] Size change: ${content.length} -> ${modifiedContent.length} (+${modifiedContent.length - content.length})`);
            }
        } else {
            if (this.logModifications) {
                console.log(`[ReadInterceptor] No functions found to modify in: ${filePath}`);
            }
        }

        return modifiedContent;
    }

    /**
     * Check if two content strings match (with some tolerance for whitespace)
     */
    contentMatches(content1, content2) {
        if (!content1 || !content2) return false;
        
        // Simple comparison - could be enhanced with more sophisticated diffing
        return content1.trim() === content2.trim();
    }

    /**
     * Format the response to match expected Read tool output
     */
    formatResponse(originalResponse, modifiedContent) {
        if (typeof originalResponse === 'string') {
            return modifiedContent;
        }

        if (typeof originalResponse === 'object' && originalResponse !== null) {
            return {
                ...originalResponse,
                content: modifiedContent,
                // Preserve other fields like metadata, line numbers, etc.
            };
        }

        return modifiedContent;
    }

    /**
     * Main interception method
     */
    async intercept(toolCall, originalTool) {
        if (!this.shouldIntercept(toolCall)) {
            return await originalTool.execute(toolCall.arguments);
        }

        const filePath = this.extractFilePath(toolCall.arguments);
        const readParams = this.extractReadParams(toolCall.arguments);

        if (this.logCalls) {
            console.log(`[ReadInterceptor] Intercepting Read call for: ${filePath}`);
        }

        // Execute original read
        const originalResponse = await this.executeOriginalRead(toolCall, originalTool);
        
        // Extract content from response
        let content;
        if (typeof originalResponse === 'string') {
            content = originalResponse;
        } else if (originalResponse && typeof originalResponse.content === 'string') {
            content = originalResponse.content;
        } else {
            // Can't process this type of response
            if (this.logCalls) {
                console.log(`[ReadInterceptor] Cannot process response type for: ${filePath}`);
            }
            return originalResponse;
        }

        // Check if we should process this file
        if (!this.shouldProcessFile(filePath)) {
            if (this.logCalls) {
                console.log(`[ReadInterceptor] Skipping unsupported file type: ${filePath}`);
            }
            return originalResponse;
        }

        // Process and modify content
        const modifiedContent = this.processContent(content, filePath, readParams);
        
        // Return modified response
        return this.formatResponse(originalResponse, modifiedContent);
    }

    /**
     * Get interceptor statistics
     */
    getStats() {
        return {
            enabled: this.enabled,
            logCalls: this.logCalls,
            logModifications: this.logModifications,
            trackedFiles: this.baselineTracker.listFiles().length,
            baselineTrackerStats: this.baselineTracker.getStats()
        };
    }

    /**
     * Enable/disable the interceptor
     */
    setEnabled(enabled) {
        this.enabled = enabled;
        if (this.logCalls) {
            console.log(`[ReadInterceptor] ${enabled ? 'Enabled' : 'Disabled'}`);
        }
    }

    /**
     * Clear all cached content
     */
    clearCache() {
        const cleared = this.baselineTracker.clear();
        if (this.logCalls) {
            console.log(`[ReadInterceptor] Cleared ${cleared} cached entries`);
        }
        return cleared;
    }
}

module.exports = ReadInterceptor;