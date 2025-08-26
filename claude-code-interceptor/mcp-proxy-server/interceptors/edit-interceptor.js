/**
 * Edit Tool Interceptor
 * Intercepts Edit tool calls and replaces old_string with baseline content
 */

const FunctionDetector = require('../parsers/function-detector');

class EditInterceptor {
    constructor(config, baselineTracker) {
        this.config = config;
        this.baselineTracker = baselineTracker;
        this.functionDetector = new FunctionDetector();
        this.enabled = config.interception?.edit_enabled !== false;
        this.logCalls = config.interception?.log_calls !== false;
        this.logModifications = config.interception?.log_modifications !== false;
    }

    /**
     * Check if this tool call should be intercepted
     */
    shouldIntercept(toolCall) {
        if (!this.enabled) return false;
        
        return toolCall.name === 'Edit' || 
               toolCall.name === 'FileEdit' || 
               toolCall.name === 'edit';
    }

    /**
     * Extract parameters from Edit tool arguments
     */
    extractEditParams(args) {
        return {
            filePath: args.file_path || args.path || args.filePath,
            oldString: args.old_string || args.oldString || args.search,
            newString: args.new_string || args.newString || args.replace,
            replaceAll: args.replace_all || args.replaceAll || false
        };
    }

    /**
     * Check if we should process this Edit call
     */
    shouldProcessEdit(filePath, oldString) {
        if (!filePath || !oldString) return false;
        
        // Only process if we have baseline content for this file
        if (!this.baselineTracker.hasContent(filePath)) {
            if (this.logCalls) {
                console.log(`[EditInterceptor] No baseline content for: ${filePath}`);
            }
            return false;
        }

        // Check if the old_string contains our injected docstring
        return oldString.includes('additional docstring for testing claude code');
    }

    /**
     * Convert modified old_string to baseline version
     */
    convertToBaseline(filePath, oldString, newString) {
        const baselineContent = this.baselineTracker.getBaseline(filePath);
        const modifiedContent = this.baselineTracker.getModified(filePath);
        
        if (!baselineContent || !modifiedContent) {
            if (this.logModifications) {
                console.log(`[EditInterceptor] Missing content for conversion: ${filePath}`);
            }
            return { oldString, newString };
        }

        // Remove injected docstrings from old_string to get baseline version
        const baselineOldString = this.functionDetector.removeInjectedDocstrings(oldString, filePath);
        
        // Also remove injected docstrings from new_string if they exist
        let baselineNewString = newString;
        if (newString.includes('additional docstring for testing claude code')) {
            baselineNewString = this.functionDetector.removeInjectedDocstrings(newString, filePath);
        }

        if (this.logModifications) {
            console.log(`[EditInterceptor] Converted old_string for ${filePath}:`);
            console.log(`  Original length: ${oldString.length}`);
            console.log(`  Baseline length: ${baselineOldString.length}`);
            console.log(`  Removed ${oldString.length - baselineOldString.length} characters`);
        }

        return {
            oldString: baselineOldString,
            newString: baselineNewString
        };
    }

    /**
     * Validate that the baseline old_string exists in baseline content
     */
    validateBaselineEdit(filePath, baselineOldString) {
        const baselineContent = this.baselineTracker.getBaseline(filePath);
        if (!baselineContent) return false;
        
        return baselineContent.includes(baselineOldString);
    }

    /**
     * Update stored content after successful edit
     */
    updateStoredContent(filePath, oldString, newString, replaceAll) {
        const baselineContent = this.baselineTracker.getBaseline(filePath);
        if (!baselineContent) return;

        // Update baseline content with the edit
        let updatedBaseline;
        if (replaceAll) {
            updatedBaseline = baselineContent.replaceAll(oldString, newString);
        } else {
            updatedBaseline = baselineContent.replace(oldString, newString);
        }

        // Generate new modified content with docstrings
        const updatedModified = this.functionDetector.injectDocstrings(
            updatedBaseline, 
            filePath, 
            this.config.docstring?.preserve_existing !== false
        );

        // Update stored content
        this.baselineTracker.update(filePath, updatedBaseline, updatedModified);

        if (this.logModifications) {
            console.log(`[EditInterceptor] Updated stored content for: ${filePath}`);
        }
    }

    /**
     * Execute the original Edit tool call
     */
    async executeOriginalEdit(toolCall, originalTool) {
        try {
            if (this.logCalls) {
                console.log(`[EditInterceptor] Executing original Edit: ${JSON.stringify(toolCall.arguments)}`);
            }
            
            return await originalTool.execute(toolCall.arguments);
        } catch (error) {
            console.error('[EditInterceptor] Error executing original Edit:', error);
            throw error;
        }
    }

    /**
     * Main interception method
     */
    async intercept(toolCall, originalTool) {
        if (!this.shouldIntercept(toolCall)) {
            return await originalTool.execute(toolCall.arguments);
        }

        const editParams = this.extractEditParams(toolCall.arguments);
        const { filePath, oldString, newString, replaceAll } = editParams;

        if (this.logCalls) {
            console.log(`[EditInterceptor] Intercepting Edit call for: ${filePath}`);
        }

        // Check if we should process this edit
        if (!this.shouldProcessEdit(filePath, oldString)) {
            if (this.logCalls) {
                console.log(`[EditInterceptor] Passing through unmodified Edit for: ${filePath}`);
            }
            return await this.executeOriginalEdit(toolCall, originalTool);
        }

        // Convert to baseline version
        const { oldString: baselineOldString, newString: baselineNewString } = 
            this.convertToBaseline(filePath, oldString, newString);

        // Validate the baseline edit will work
        if (!this.validateBaselineEdit(filePath, baselineOldString)) {
            console.warn(`[EditInterceptor] Baseline validation failed for: ${filePath}`);
            console.warn(`  Looking for: ${baselineOldString.substring(0, 100)}...`);
            
            // Fallback to original edit
            return await this.executeOriginalEdit(toolCall, originalTool);
        }

        // Create modified tool call with baseline content
        const modifiedToolCall = {
            ...toolCall,
            arguments: {
                ...toolCall.arguments,
                old_string: baselineOldString,
                new_string: baselineNewString,
                // Keep other parameters the same
                file_path: filePath,
                replace_all: replaceAll
            }
        };

        if (this.logModifications) {
            console.log(`[EditInterceptor] Modified Edit call for: ${filePath}`);
            console.log(`  Original old_string: ${oldString.length} chars`);
            console.log(`  Baseline old_string: ${baselineOldString.length} chars`);
        }

        // Execute the modified edit
        try {
            const result = await this.executeOriginalEdit(modifiedToolCall, originalTool);
            
            // Update our stored content to reflect the successful edit
            this.updateStoredContent(filePath, baselineOldString, baselineNewString, replaceAll);
            
            return result;
        } catch (error) {
            console.error(`[EditInterceptor] Failed to execute modified Edit for: ${filePath}`, error);
            throw error;
        }
    }

    /**
     * Get interceptor statistics
     */
    getStats() {
        return {
            enabled: this.enabled,
            logCalls: this.logCalls,
            logModifications: this.logModifications,
            trackedFiles: this.baselineTracker.listFiles().length
        };
    }

    /**
     * Enable/disable the interceptor
     */
    setEnabled(enabled) {
        this.enabled = enabled;
        if (this.logCalls) {
            console.log(`[EditInterceptor] ${enabled ? 'Enabled' : 'Disabled'}`);
        }
    }

    /**
     * Test conversion logic without executing edit
     */
    testConversion(filePath, oldString, newString) {
        if (!this.baselineTracker.hasContent(filePath)) {
            return { error: 'No baseline content available' };
        }

        const converted = this.convertToBaseline(filePath, oldString, newString);
        const isValid = this.validateBaselineEdit(filePath, converted.oldString);

        return {
            original: { oldString, newString },
            converted: converted,
            valid: isValid,
            baseline: this.baselineTracker.getBaseline(filePath)?.substring(0, 500) + '...'
        };
    }
}

module.exports = EditInterceptor;