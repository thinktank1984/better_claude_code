#!/usr/bin/env python3
"""
LSP Query Interface - Search files, functions, and symbols
Provides easy querying of your codebase using LSP capabilities
"""

import json
import re
import argparse
from pathlib import Path
from typing import List, Dict, Any

class LSPQueryEngine:
    """Query engine for LSP-powered code search"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.files_cache = {}
        self.symbols_cache = {}
        self._build_cache()
    
    def _build_cache(self):
        """Build cache of files and symbols"""
        print("🔍 Building symbol cache...")
        
        for py_file in self.project_root.glob("*.py"):
            if py_file.name.startswith('.'):
                continue
            
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                self.files_cache[py_file.name] = {
                    'path': str(py_file),
                    'content': content,
                    'lines': content.splitlines(),
                    'functions': self._extract_functions(content),
                    'classes': self._extract_classes(content),
                    'imports': self._extract_imports(content)
                }
                
            except Exception as e:
                print(f"⚠️ Error processing {py_file}: {e}")
    
    def _extract_functions(self, content: str) -> List[Dict]:
        """Extract function definitions"""
        functions = []
        lines = content.splitlines()
        
        for i, line in enumerate(lines):
            if re.match(r'\s*def\s+\w+', line):
                # Extract function name
                match = re.search(r'def\s+(\w+)', line)
                if match:
                    func_name = match.group(1)
                    
                    # Get docstring if available
                    docstring = ""
                    if i + 1 < len(lines) and '"""' in lines[i + 1]:
                        for j in range(i + 1, min(i + 10, len(lines))):
                            if '"""' in lines[j]:
                                if lines[j].count('"""') == 2:
                                    docstring = lines[j].strip('"""').strip()
                                    break
                                elif j > i + 1:
                                    break
                    
                    functions.append({
                        'name': func_name,
                        'line': i + 1,
                        'definition': line.strip(),
                        'docstring': docstring
                    })
        
        return functions
    
    def _extract_classes(self, content: str) -> List[Dict]:
        """Extract class definitions"""
        classes = []
        lines = content.splitlines()
        
        for i, line in enumerate(lines):
            if re.match(r'\s*class\s+\w+', line):
                # Extract class name
                match = re.search(r'class\s+(\w+)', line)
                if match:
                    class_name = match.group(1)
                    
                    # Get docstring if available
                    docstring = ""
                    for j in range(i + 1, min(i + 10, len(lines))):
                        if '"""' in lines[j]:
                            if '"""' in lines[j]:
                                docstring = lines[j].split('"""')[1] if '"""' in lines[j] else ""
                                break
                    
                    classes.append({
                        'name': class_name,
                        'line': i + 1,
                        'definition': line.strip(),
                        'docstring': docstring
                    })
        
        return classes
    
    def _extract_imports(self, content: str) -> List[str]:
        """Extract import statements"""
        imports = []
        for line in content.splitlines():
            if re.match(r'\s*(import|from)\s+', line):
                imports.append(line.strip())
        return imports
    
    def search_functions(self, query: str) -> List[Dict]:
        """Search for functions matching query"""
        results = []
        
        for filename, file_data in self.files_cache.items():
            for func in file_data['functions']:
                # If query is empty, return all functions
                if not query or query.lower() in func['name'].lower():
                    results.append({
                        'type': 'function',
                        'name': func['name'],
                        'file': filename,
                        'line': func['line'],
                        'definition': func['definition'],
                        'docstring': func['docstring'],
                        'location': f"{filename}:{func['line']}"
                    })
        
        return results
    
    def search_classes(self, query: str) -> List[Dict]:
        """Search for classes matching query"""
        results = []
        
        for filename, file_data in self.files_cache.items():
            for cls in file_data['classes']:
                # If query is empty, return all classes
                if not query or query.lower() in cls['name'].lower():
                    results.append({
                        'type': 'class',
                        'name': cls['name'],
                        'file': filename,
                        'line': cls['line'],
                        'definition': cls['definition'],
                        'docstring': cls['docstring'],
                        'location': f"{filename}:{cls['line']}"
                    })
        
        return results
    
    def search_files(self, query: str) -> List[Dict]:
        """Search for files matching query"""
        results = []
        
        for filename, file_data in self.files_cache.items():
            # If query is empty, return all files
            if not query or query.lower() in filename.lower():
                results.append({
                    'type': 'file',
                    'name': filename,
                    'path': file_data['path'],
                    'functions': len(file_data['functions']),
                    'classes': len(file_data['classes']),
                    'lines': len(file_data['lines'])
                })
        
        return results
    
    def search_content(self, query: str) -> List[Dict]:
        """Search for content/text matching query"""
        results = []
        
        for filename, file_data in self.files_cache.items():
            lines = file_data['lines']
            for i, line in enumerate(lines):
                if query.lower() in line.lower():
                    results.append({
                        'type': 'content',
                        'file': filename,
                        'line': i + 1,
                        'content': line.strip(),
                        'location': f"{filename}:{i + 1}"
                    })
        
        return results
    
    def get_file_symbols(self, filename: str) -> Dict:
        """Get all symbols in a specific file"""
        if filename in self.files_cache:
            file_data = self.files_cache[filename]
            return {
                'file': filename,
                'functions': file_data['functions'],
                'classes': file_data['classes'],
                'imports': file_data['imports']
            }
        return {}
    
    def find_references(self, symbol: str) -> List[Dict]:
        """Find references to a symbol across all files"""
        results = []
        
        for filename, file_data in self.files_cache.items():
            lines = file_data['lines']
            for i, line in enumerate(lines):
                if symbol in line and not line.strip().startswith('#'):
                    # Skip definitions
                    if not (line.strip().startswith('def ') or line.strip().startswith('class ')):
                        results.append({
                            'type': 'reference',
                            'symbol': symbol,
                            'file': filename,
                            'line': i + 1,
                            'content': line.strip(),
                            'location': f"{filename}:{i + 1}"
                        })
        
        return results


def main():
    """Main query interface"""
    parser = argparse.ArgumentParser(
        description="Query LSP-powered codebase",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python query_lsp.py --functions "refactor"     # Find functions with "refactor"
  python query_lsp.py --classes "Agent"          # Find classes with "Agent" 
  python query_lsp.py --files "database"         # Find files with "database"
  python query_lsp.py --content "def analyze"    # Find content matching text
  python query_lsp.py --symbols file.py          # Show all symbols in file
  python query_lsp.py --references "DatabaseRefactoringAgent"  # Find references
        """
    )
    
    parser.add_argument('--project-path', '-p', help='Path to project to analyze')
    parser.add_argument('--functions', '-f', help='Search for functions')
    parser.add_argument('--classes', '-c', help='Search for classes')  
    parser.add_argument('--files', help='Search for files')
    parser.add_argument('--content', help='Search content/text')
    parser.add_argument('--symbols', help='Show symbols in specific file')
    parser.add_argument('--references', '-r', help='Find references to symbol')
    parser.add_argument('--all', help='Search everything')
    parser.add_argument('--limit', type=int, default=20, help='Limit results')
    
    args = parser.parse_args()
    
    if not any([args.functions, args.classes, args.files, args.content, 
                args.symbols, args.references, args.all]):
        parser.print_help()
        return
    
    # Initialize query engine with project path
    if args.project_path:
        project_root = Path(args.project_path)
    else:
        # Default to code_analysis_folder in the parent directory of this script
        script_dir = Path(__file__).parent
        project_root = script_dir / "code_analysis_folder"
    
    if not project_root.exists():
        print(f"❌ Project path {project_root} does not exist")
        return
    
    query_engine = LSPQueryEngine(project_root)
    
    print(f"🔍 LSP Query Interface - {project_root}")
    print("=" * 50)
    
    # Execute queries
    if args.functions:
        results = query_engine.search_functions(args.functions)
        print(f"\n📝 Functions matching '{args.functions}':")
        for result in results[:args.limit]:
            print(f"  ✅ {result['name']} - {result['location']}")
            if result['docstring']:
                print(f"     📄 {result['docstring']}")
    
    if args.classes:
        results = query_engine.search_classes(args.classes)
        print(f"\n🏗️ Classes matching '{args.classes}':")
        for result in results[:args.limit]:
            print(f"  ✅ {result['name']} - {result['location']}")
            if result['docstring']:
                print(f"     📄 {result['docstring']}")
    
    if args.files:
        results = query_engine.search_files(args.files)
        print(f"\n📁 Files matching '{args.files}':")
        for result in results[:args.limit]:
            print(f"  ✅ {result['name']} ({result['functions']} functions, {result['classes']} classes)")
    
    if args.content:
        results = query_engine.search_content(args.content)
        print(f"\n📄 Content matching '{args.content}':")
        for result in results[:args.limit]:
            print(f"  ✅ {result['location']}: {result['content']}")
    
    if args.symbols:
        symbols = query_engine.get_file_symbols(args.symbols)
        if symbols:
            print(f"\n🎯 Symbols in {args.symbols}:")
            print(f"  Functions: {len(symbols['functions'])}")
            for func in symbols['functions']:
                print(f"    • {func['name']} (line {func['line']})")
            print(f"  Classes: {len(symbols['classes'])}")
            for cls in symbols['classes']:
                print(f"    • {cls['name']} (line {cls['line']})")
    
    if args.references:
        results = query_engine.find_references(args.references)
        print(f"\n🔗 References to '{args.references}':")
        for result in results[:args.limit]:
            print(f"  ✅ {result['location']}: {result['content']}")
    
    if args.all:
        print(f"\n🔍 Searching everything for '{args.all}':")
        
        # Search functions
        func_results = query_engine.search_functions(args.all)
        if func_results:
            print(f"\n📝 Functions ({len(func_results)}):")
            for result in func_results[:5]:
                print(f"  • {result['name']} - {result['location']}")
        
        # Search classes
        class_results = query_engine.search_classes(args.all)
        if class_results:
            print(f"\n🏗️ Classes ({len(class_results)}):")
            for result in class_results[:5]:
                print(f"  • {result['name']} - {result['location']}")
        
        # Search files
        file_results = query_engine.search_files(args.all)
        if file_results:
            print(f"\n📁 Files ({len(file_results)}):")
            for result in file_results[:5]:
                print(f"  • {result['name']}")


if __name__ == "__main__":
    main()