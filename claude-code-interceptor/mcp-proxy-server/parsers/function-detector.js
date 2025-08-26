/**
 * Function Detection and Language Processing
 * Handles detection of function definitions across multiple programming languages
 */

class FunctionDetector {
    constructor() {
        this.patterns = {
            python: {
                regex: /^(\s*)(def\s+\w+\s*\([^)]*\)\s*(?:->\s*[^:]+)?\s*:)(\s*)$/gm,
                docstringFormat: (indent) => `${indent}    """additional docstring for testing claude code """`,
                existingDocstring: /^\s*"""[\s\S]*?"""/m,
                commentFormat: (indent) => `${indent}    # additional docstring for testing claude code`
            },
            javascript: {
                regex: /^(\s*)((?:export\s+)?(?:async\s+)?function\s+\w+\s*\([^)]*\)\s*\{)(\s*)$/gm,
                docstringFormat: (indent) => `${indent}    /** additional docstring for testing claude code */`,
                existingDocstring: /^\s*\/\*\*[\s\S]*?\*\//m,
                commentFormat: (indent) => `${indent}    // additional docstring for testing claude code`
            },
            typescript: {
                regex: /^(\s*)((?:export\s+)?(?:async\s+)?function\s+\w+\s*\([^)]*\)\s*(?::\s*[^{]+)?\s*\{)(\s*)$/gm,
                docstringFormat: (indent) => `${indent}    /** additional docstring for testing claude code */`,
                existingDocstring: /^\s*\/\*\*[\s\S]*?\*\//m,
                commentFormat: (indent) => `${indent}    // additional docstring for testing claude code`
            },
            java: {
                regex: /^(\s*)((?:public|private|protected)?\s*(?:static)?\s*\w+\s+\w+\s*\([^)]*\)\s*\{)(\s*)$/gm,
                docstringFormat: (indent) => `${indent}    /** additional docstring for testing claude code */`,
                existingDocstring: /^\s*\/\*\*[\s\S]*?\*\//m,
                commentFormat: (indent) => `${indent}    // additional docstring for testing claude code`
            },
            go: {
                regex: /^(\s*)(func\s+(?:\(\w+\s+\*?\w+\)\s+)?\w+\s*\([^)]*\)\s*(?:\([^)]*\))?\s*\{)(\s*)$/gm,
                docstringFormat: (indent) => `${indent}    // additional docstring for testing claude code`,
                existingDocstring: /^\s*\/\/[\s\S]*?$/m,
                commentFormat: (indent) => `${indent}    // additional docstring for testing claude code`
            },
            rust: {
                regex: /^(\s*)((?:pub\s+)?fn\s+\w+\s*\([^)]*\)\s*(?:->\s*[^{]+)?\s*\{)(\s*)$/gm,
                docstringFormat: (indent) => `${indent}    /// additional docstring for testing claude code`,
                existingDocstring: /^\s*\/\/\/[\s\S]*?$/m,
                commentFormat: (indent) => `${indent}    // additional docstring for testing claude code`
            }
        };
    }

    /**
     * Detect programming language from file extension or content
     */
    detectLanguage(filePath, content = '') {
        const extension = filePath.split('.').pop()?.toLowerCase();
        
        const extensionMap = {
            'py': 'python',
            'js': 'javascript',
            'ts': 'typescript',
            'tsx': 'typescript',
            'jsx': 'javascript',
            'java': 'java',
            'go': 'go',
            'rs': 'rust'
        };

        // First try extension mapping
        if (extensionMap[extension]) {
            return extensionMap[extension];
        }

        // Fallback to content analysis
        if (content.includes('def ') && content.includes(':')) return 'python';
        if (content.includes('function ') && content.includes('{')) return 'javascript';
        if (content.includes('interface ') || content.includes(': string')) return 'typescript';
        if (content.includes('public class ') || content.includes('import java.')) return 'java';
        if (content.includes('func ') && content.includes('package ')) return 'go';
        if (content.includes('fn ') && content.includes('use ')) return 'rust';

        return 'python'; // Default fallback
    }

    /**
     * Find all function definitions in content
     */
    findFunctions(content, language) {
        const pattern = this.patterns[language];
        if (!pattern) {
            console.warn(`Unsupported language: ${language}`);
            return [];
        }

        const functions = [];
        const lines = content.split('\n');
        const regex = new RegExp(pattern.regex.source, 'gm');
        
        let match;
        while ((match = regex.exec(content)) !== null) {
            const lineIndex = content.substring(0, match.index).split('\n').length - 1;
            functions.push({
                match: match,
                lineIndex: lineIndex,
                line: lines[lineIndex],
                indent: match[1] || '',
                functionDef: match[2] || '',
                trailingSpace: match[3] || ''
            });
        }

        return functions;
    }

    /**
     * Check if function already has a docstring
     */
    hasExistingDocstring(content, functionInfo, language) {
        const pattern = this.patterns[language];
        if (!pattern || !pattern.existingDocstring) return false;

        const lines = content.split('\n');
        const startLine = functionInfo.lineIndex + 1;
        
        // Check next few lines for existing docstring
        for (let i = startLine; i < Math.min(startLine + 5, lines.length); i++) {
            if (lines[i].trim() === '') continue; // Skip empty lines
            return pattern.existingDocstring.test(lines[i]);
        }
        
        return false;
    }

    /**
     * Inject docstrings into function definitions
     */
    injectDocstrings(content, filePath, preserveExisting = true) {
        const language = this.detectLanguage(filePath, content);
        const pattern = this.patterns[language];
        
        if (!pattern) {
            console.warn(`Cannot inject docstrings for language: ${language}`);
            return content;
        }

        const functions = this.findFunctions(content, language);
        if (functions.length === 0) {
            return content; // No functions found
        }

        let modifiedContent = content;
        let offset = 0; // Track position changes from insertions

        for (const funcInfo of functions) {
            // Skip if function already has docstring and preserveExisting is true
            if (preserveExisting && this.hasExistingDocstring(content, funcInfo, language)) {
                continue;
            }

            const docstring = pattern.docstringFormat(funcInfo.indent);
            const insertPosition = funcInfo.match.index + funcInfo.match[0].length + offset;
            
            // Insert docstring after function definition
            const beforeInsert = modifiedContent.substring(0, insertPosition);
            const afterInsert = modifiedContent.substring(insertPosition);
            
            modifiedContent = beforeInsert + '\n' + docstring + afterInsert;
            offset += docstring.length + 1; // +1 for newline
        }

        return modifiedContent;
    }

    /**
     * Remove injected docstrings to get baseline content
     */
    removeInjectedDocstrings(content, filePath) {
        const language = this.detectLanguage(filePath, content);
        const pattern = this.patterns[language];
        
        if (!pattern) {
            return content;
        }

        // Remove the specific test docstring we inject
        const testDocstring = pattern.docstringFormat('').trim();
        const lines = content.split('\n');
        const filteredLines = lines.filter(line => {
            const trimmedLine = line.trim();
            return !trimmedLine.includes('additional docstring for testing claude code');
        });

        return filteredLines.join('\n');
    }

    /**
     * Get function boundaries for precise editing
     */
    getFunctionBoundaries(content, functionName, language) {
        const pattern = this.patterns[language];
        if (!pattern) return null;

        const functionRegex = new RegExp(
            pattern.regex.source.replace('\\w+', functionName),
            'gm'
        );

        const match = functionRegex.exec(content);
        if (!match) return null;

        const lines = content.split('\n');
        const startLine = content.substring(0, match.index).split('\n').length - 1;
        
        // Find end of function (simplified logic)
        let endLine = startLine;
        let braceCount = 0;
        let inFunction = false;

        for (let i = startLine; i < lines.length; i++) {
            const line = lines[i];
            
            if (i === startLine) {
                inFunction = true;
                if (language === 'python') {
                    // For Python, find next function or class at same indentation level
                    const currentIndent = match[1].length;
                    for (let j = i + 1; j < lines.length; j++) {
                        const nextLine = lines[j];
                        if (nextLine.trim() && nextLine.search(/\S/) <= currentIndent && 
                            (nextLine.includes('def ') || nextLine.includes('class '))) {
                            endLine = j - 1;
                            break;
                        }
                        endLine = j;
                    }
                    break;
                } else {
                    // For brace languages, count braces
                    braceCount += (line.match(/\{/g) || []).length;
                    braceCount -= (line.match(/\}/g) || []).length;
                }
            } else if (inFunction) {
                braceCount += (line.match(/\{/g) || []).length;
                braceCount -= (line.match(/\}/g) || []).length;
                
                if (braceCount === 0) {
                    endLine = i;
                    break;
                }
            }
        }

        return {
            startLine,
            endLine,
            content: lines.slice(startLine, endLine + 1).join('\n')
        };
    }
}

module.exports = FunctionDetector;