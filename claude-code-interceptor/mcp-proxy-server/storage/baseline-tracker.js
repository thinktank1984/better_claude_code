/**
 * Baseline Content Tracker
 * Manages mapping between original file content and modified content with injected docstrings
 */

class BaselineTracker {
    constructor(config = {}) {
        this.contentMap = new Map();
        this.lastModified = new Map();
        this.config = {
            maxAge: config.maxAge || 7200000, // 2 hours default
            maxEntries: config.maxEntries || 1000,
            cleanupInterval: config.cleanupInterval || 3600000 // 1 hour
        };
        
        // Start cleanup timer
        if (this.config.cleanupInterval > 0) {
            this.cleanupTimer = setInterval(() => {
                this.cleanup();
            }, this.config.cleanupInterval);
        }
    }

    /**
     * Store baseline and modified content for a file
     */
    store(filePath, baseline, modified) {
        const entry = {
            baseline: baseline,
            modified: modified,
            timestamp: Date.now(),
            accessCount: 1
        };

        this.contentMap.set(filePath, entry);
        this.lastModified.set(filePath, Date.now());

        // Check if we need to clean up old entries
        if (this.contentMap.size > this.config.maxEntries) {
            this.cleanupOldest(Math.floor(this.config.maxEntries * 0.8));
        }

        if (this.config.debug) {
            console.log(`[BaselineTracker] Stored content for ${filePath}`);
        }
    }

    /**
     * Get baseline content for a file
     */
    getBaseline(filePath) {
        const entry = this.contentMap.get(filePath);
        if (!entry) {
            return null;
        }

        // Update access count and timestamp
        entry.accessCount++;
        entry.lastAccess = Date.now();
        
        return entry.baseline;
    }

    /**
     * Get modified content for a file
     */
    getModified(filePath) {
        const entry = this.contentMap.get(filePath);
        if (!entry) {
            return null;
        }

        entry.accessCount++;
        entry.lastAccess = Date.now();
        
        return entry.modified;
    }

    /**
     * Check if we have content for a file
     */
    hasContent(filePath) {
        return this.contentMap.has(filePath);
    }

    /**
     * Update stored content
     */
    update(filePath, baseline, modified) {
        const entry = this.contentMap.get(filePath);
        if (entry) {
            entry.baseline = baseline;
            entry.modified = modified;
            entry.timestamp = Date.now();
            entry.accessCount++;
        } else {
            this.store(filePath, baseline, modified);
        }
    }

    /**
     * Remove content for a file
     */
    remove(filePath) {
        const removed = this.contentMap.delete(filePath);
        this.lastModified.delete(filePath);
        
        if (this.config.debug && removed) {
            console.log(`[BaselineTracker] Removed content for ${filePath}`);
        }
        
        return removed;
    }

    /**
     * Get content info for a file
     */
    getInfo(filePath) {
        const entry = this.contentMap.get(filePath);
        if (!entry) {
            return null;
        }

        return {
            hasBaseline: !!entry.baseline,
            hasModified: !!entry.modified,
            timestamp: entry.timestamp,
            lastAccess: entry.lastAccess || entry.timestamp,
            accessCount: entry.accessCount,
            baselineLength: entry.baseline ? entry.baseline.length : 0,
            modifiedLength: entry.modified ? entry.modified.length : 0,
            sizeDifference: entry.modified && entry.baseline ? 
                entry.modified.length - entry.baseline.length : 0
        };
    }

    /**
     * Clean up old entries based on age
     */
    cleanup(maxAge = null) {
        const cutoffTime = Date.now() - (maxAge || this.config.maxAge);
        let removedCount = 0;

        for (const [filePath, entry] of this.contentMap.entries()) {
            const lastActivity = Math.max(entry.timestamp, entry.lastAccess || 0);
            if (lastActivity < cutoffTime) {
                this.contentMap.delete(filePath);
                this.lastModified.delete(filePath);
                removedCount++;
            }
        }

        if (this.config.debug && removedCount > 0) {
            console.log(`[BaselineTracker] Cleaned up ${removedCount} old entries`);
        }

        return removedCount;
    }

    /**
     * Clean up oldest entries to keep under maxEntries limit
     */
    cleanupOldest(targetSize) {
        if (this.contentMap.size <= targetSize) {
            return 0;
        }

        // Sort entries by last activity (timestamp or lastAccess)
        const entries = Array.from(this.contentMap.entries());
        entries.sort((a, b) => {
            const aActivity = Math.max(a[1].timestamp, a[1].lastAccess || 0);
            const bActivity = Math.max(b[1].timestamp, b[1].lastAccess || 0);
            return aActivity - bActivity; // Oldest first
        });

        const toRemove = entries.slice(0, this.contentMap.size - targetSize);
        let removedCount = 0;

        for (const [filePath] of toRemove) {
            if (this.contentMap.delete(filePath)) {
                this.lastModified.delete(filePath);
                removedCount++;
            }
        }

        if (this.config.debug && removedCount > 0) {
            console.log(`[BaselineTracker] Removed ${removedCount} oldest entries`);
        }

        return removedCount;
    }

    /**
     * Get statistics about tracked content
     */
    getStats() {
        const entries = Array.from(this.contentMap.values());
        const now = Date.now();

        return {
            totalEntries: this.contentMap.size,
            oldestEntry: entries.length > 0 ? 
                Math.min(...entries.map(e => e.timestamp)) : null,
            newestEntry: entries.length > 0 ? 
                Math.max(...entries.map(e => e.timestamp)) : null,
            totalAccessCount: entries.reduce((sum, e) => sum + e.accessCount, 0),
            averageAccessCount: entries.length > 0 ? 
                entries.reduce((sum, e) => sum + e.accessCount, 0) / entries.length : 0,
            totalBaselineSize: entries.reduce((sum, e) => sum + (e.baseline?.length || 0), 0),
            totalModifiedSize: entries.reduce((sum, e) => sum + (e.modified?.length || 0), 0),
            averageAge: entries.length > 0 ? 
                entries.reduce((sum, e) => sum + (now - e.timestamp), 0) / entries.length : 0
        };
    }

    /**
     * List all tracked files
     */
    listFiles() {
        return Array.from(this.contentMap.keys());
    }

    /**
     * Export content for debugging or backup
     */
    export() {
        const data = {};
        for (const [filePath, entry] of this.contentMap.entries()) {
            data[filePath] = {
                baseline: entry.baseline,
                modified: entry.modified,
                timestamp: entry.timestamp,
                lastAccess: entry.lastAccess,
                accessCount: entry.accessCount
            };
        }
        return data;
    }

    /**
     * Import content from backup
     */
    import(data) {
        let importedCount = 0;
        for (const [filePath, entry] of Object.entries(data)) {
            if (entry.baseline && entry.modified) {
                this.contentMap.set(filePath, {
                    baseline: entry.baseline,
                    modified: entry.modified,
                    timestamp: entry.timestamp || Date.now(),
                    lastAccess: entry.lastAccess,
                    accessCount: entry.accessCount || 1
                });
                importedCount++;
            }
        }

        if (this.config.debug) {
            console.log(`[BaselineTracker] Imported ${importedCount} entries`);
        }

        return importedCount;
    }

    /**
     * Clear all stored content
     */
    clear() {
        const count = this.contentMap.size;
        this.contentMap.clear();
        this.lastModified.clear();
        
        if (this.config.debug) {
            console.log(`[BaselineTracker] Cleared ${count} entries`);
        }
        
        return count;
    }

    /**
     * Destroy the tracker and clean up resources
     */
    destroy() {
        if (this.cleanupTimer) {
            clearInterval(this.cleanupTimer);
            this.cleanupTimer = null;
        }
        this.clear();
    }
}

module.exports = BaselineTracker;