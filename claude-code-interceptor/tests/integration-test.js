/**
 * Integration Test for Claude Code Interceptor
 * Tests Read and Edit tool interception functionality
 */

const path = require('path');
const fs = require('fs').promises;
const axios = require('axios');

// Import our components
const MCPProxyServer = require('../mcp-proxy-server/server');

class InterceptorTest {
    constructor() {
        this.server = null;
        this.baseURL = 'http://localhost:8080';
        this.testFilesDir = path.join(__dirname, 'test-files');
        this.tempDir = path.join(__dirname, 'temp');
    }

    async setup() {
        console.log('Setting up test environment...');
        
        // Create temp directory
        await fs.mkdir(this.tempDir, { recursive: true });
        
        // Start proxy server
        this.server = new MCPProxyServer();
        await this.server.start();
        
        // Wait for server to be ready
        await this.waitForServer();
        
        console.log('✓ Test environment ready');
    }

    async teardown() {
        console.log('Tearing down test environment...');
        
        if (this.server) {
            await this.server.stop();
        }
        
        // Clean up temp files
        try {
            await fs.rmdir(this.tempDir, { recursive: true });
        } catch (error) {
            // Ignore cleanup errors
        }
        
        console.log('✓ Test environment cleaned up');
    }

    async waitForServer(maxAttempts = 10) {
        for (let i = 0; i < maxAttempts; i++) {
            try {
                await axios.get(`${this.baseURL}/health`);
                return;
            } catch (error) {
                if (i === maxAttempts - 1) {
                    throw new Error('Server failed to start');
                }
                await new Promise(resolve => setTimeout(resolve, 1000));
            }
        }
    }

    async createTempFile(filename, content) {
        const filePath = path.join(this.tempDir, filename);
        await fs.writeFile(filePath, content);
        return filePath;
    }

    async testReadInterception() {
        console.log('\nTesting Read tool interception...');
        
        const originalContent = `def test_function():
    return "hello world"

def another_function(x, y):
    return x + y`;
        
        const testFile = await this.createTempFile('test_read.py', originalContent);
        
        // Simulate Read tool call
        const response = await axios.post(`${this.baseURL}/tools/call`, {
            name: 'Read',
            arguments: {
                file_path: testFile
            }
        });
        
        const modifiedContent = response.data;
        
        // Verify docstrings were injected
        if (modifiedContent.includes('additional docstring for testing claude code')) {
            console.log('✓ Read interception working - docstrings injected');
        } else {
            throw new Error('Read interception failed - no docstrings found');
        }
        
        // Verify original functions are still present
        if (modifiedContent.includes('test_function') && modifiedContent.includes('another_function')) {
            console.log('✓ Original function definitions preserved');
        } else {
            throw new Error('Original function definitions not preserved');
        }
        
        return { originalContent, modifiedContent, testFile };
    }

    async testEditInterception() {
        console.log('\nTesting Edit tool interception...');
        
        // First, do a Read to populate baseline tracker
        const readResult = await this.testReadInterception();
        const { modifiedContent, testFile } = readResult;
        
        // Now try to edit the modified content
        const oldString = `def test_function():
    """additional docstring for testing claude code """
    return "hello world"`;
        
        const newString = `def test_function():
    """additional docstring for testing claude code """
    return "hello modified world"`;
        
        // Simulate Edit tool call
        const response = await axios.post(`${this.baseURL}/tools/call`, {
            name: 'Edit',
            arguments: {
                file_path: testFile,
                old_string: oldString,
                new_string: newString
            }
        });
        
        if (response.data.success) {
            console.log('✓ Edit interception working - edit applied to baseline');
        } else {
            throw new Error('Edit interception failed');
        }
        
        // Verify the actual file was edited correctly
        const fileContent = await fs.readFile(testFile, 'utf8');
        if (fileContent.includes('hello modified world') && !fileContent.includes('additional docstring for testing claude code')) {
            console.log('✓ File edited with baseline content (no injected docstrings)');
        } else {
            throw new Error('File not edited correctly - baseline conversion failed');
        }
        
        return response.data;
    }

    async testJavaScriptFunctions() {
        console.log('\nTesting JavaScript function detection...');
        
        const jsContent = `function calculateArea(width, height) {
    return width * height;
}

const calculatePerimeter = (width, height) => {
    return 2 * (width + height);
};`;
        
        const testFile = await this.createTempFile('test_js.js', jsContent);
        
        const response = await axios.post(`${this.baseURL}/tools/call`, {
            name: 'Read',
            arguments: {
                file_path: testFile
            }
        });
        
        const modifiedContent = response.data;
        
        if (modifiedContent.includes('/** additional docstring for testing claude code */')) {
            console.log('✓ JavaScript function detection working');
        } else {
            throw new Error('JavaScript function detection failed');
        }
        
        return modifiedContent;
    }

    async testStatisticsEndpoint() {
        console.log('\nTesting statistics endpoint...');
        
        const response = await axios.get(`${this.baseURL}/stats`);
        const stats = response.data;
        
        if (stats.interceptedReads > 0) {
            console.log('✓ Read interceptions tracked in statistics');
        } else {
            console.log('⚠ No read interceptions in statistics (may be normal)');
        }
        
        console.log(`  Total requests: ${stats.totalRequests}`);
        console.log(`  Intercepted reads: ${stats.interceptedReads}`);
        console.log(`  Intercepted edits: ${stats.interceptedEdits}`);
        
        return stats;
    }

    async testConfigurationEndpoint() {
        console.log('\nTesting configuration endpoint...');
        
        const response = await axios.get(`${this.baseURL}/config`);
        const config = response.data;
        
        if (config.interception && config.interception.read_enabled) {
            console.log('✓ Configuration endpoint working');
        } else {
            throw new Error('Configuration endpoint failed');
        }
        
        return config;
    }

    async testHealthEndpoint() {
        console.log('\nTesting health endpoint...');
        
        const response = await axios.get(`${this.baseURL}/health`);
        const health = response.data;
        
        if (health.status === 'healthy') {
            console.log('✓ Health endpoint working');
        } else {
            throw new Error('Health endpoint failed');
        }
        
        return health;
    }

    async runAllTests() {
        try {
            await this.setup();
            
            console.log('Running Claude Code Interceptor Integration Tests');
            console.log('================================================');
            
            await this.testHealthEndpoint();
            await this.testConfigurationEndpoint();
            await this.testReadInterception();
            await this.testEditInterception();
            await this.testJavaScriptFunctions();
            await this.testStatisticsEndpoint();
            
            console.log('\n✅ All tests passed!');
            console.log('Claude Code Interceptor is working correctly.');
            
        } catch (error) {
            console.error('\n❌ Test failed:', error.message);
            throw error;
        } finally {
            await this.teardown();
        }
    }
}

// Run tests if this file is executed directly
if (require.main === module) {
    const test = new InterceptorTest();
    test.runAllTests().catch((error) => {
        console.error('Test suite failed:', error);
        process.exit(1);
    });
}

module.exports = InterceptorTest;