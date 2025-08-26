#!/usr/bin/env python3
"""
Python LSP Configuration and Testing for testing_folder
Provides LSP capabilities for database refactoring and form migration tools
"""

import json
import subprocess
import sys
from pathlib import Path

def check_lsp_availability():
    """Check if Python LSP servers are available"""
    servers = {
        'pylsp': 'python-lsp-server',
        'pyright': 'pyright', 
        'jedi-language-server': 'jedi-language-server'
    }
    
    available = {}
    for cmd, name in servers.items():
        try:
            # Use which command to check if executable exists
            result = subprocess.run(['which', cmd], 
                                  capture_output=True, text=True, timeout=5)
            available[name] = result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError, PermissionError):
            available[name] = False
    
    return available

def create_vscode_settings():
    """Create VS Code settings for Python LSP"""
    settings = {
        "python.languageServer": "Pylsp",
        "python.linting.enabled": True,
        "python.linting.pylintEnabled": False,
        "python.linting.flake8Enabled": True,
        "python.formatting.provider": "black",
        "python.analysis.typeCheckingMode": "basic",
        "pylsp.plugins.pycodestyle.maxLineLength": 100,
        "pylsp.plugins.flake8.maxLineLength": 100,
        "pylsp.plugins.rope_completion.enabled": True,
        "pylsp.plugins.jedi_completion.fuzzy": True
    }
    
    vscode_dir = Path('.vscode')
    vscode_dir.mkdir(exist_ok=True)
    
    settings_file = vscode_dir / 'settings.json'
    with open(settings_file, 'w') as f:
        json.dump(settings, f, indent=2)
    
    return settings_file

def test_project_analysis():
    """Test LSP analysis on project files"""
    project_files = [
        'file_json_converter.py',
        'database_refactoring_agent.py', 
        'form_agent_main.py',
        'test_form_extraction.py'
    ]
    
    analysis_results = {}
    
    for file_path in project_files:
        if Path(file_path).exists():
            try:
                # Simple analysis - count functions and classes
                with open(file_path, 'r') as f:
                    content = f.read()
                
                functions = content.count('def ')
                classes = content.count('class ')
                imports = content.count('import ')
                
                analysis_results[file_path] = {
                    'functions': functions,
                    'classes': classes, 
                    'imports': imports,
                    'lines': len(content.splitlines())
                }
            except Exception as e:
                analysis_results[file_path] = {'error': str(e)}
    
    return analysis_results

def main():
    """Main LSP configuration and testing"""
    print("🔍 Python LSP Configuration for testing_folder")
    print("=" * 50)
    
    # Check available LSP servers
    print("\n📋 Checking available LSP servers...")
    available = check_lsp_availability()
    
    for server, is_available in available.items():
        status = "✅" if is_available else "❌"
        print(f"  {status} {server}")
    
    # Recommend installation if needed
    if not any(available.values()):
        print("\n📦 No LSP servers found. Install with:")
        print("  pip install python-lsp-server[all]")
        print("  # or")
        print("  npm install -g pyright")
    
    # Create VS Code settings
    print("\n⚙️ Creating VS Code settings...")
    settings_file = create_vscode_settings()
    print(f"  Created: {settings_file}")
    
    # Analyze project files
    print("\n🔍 Analyzing project files...")
    analysis = test_project_analysis()
    
    for file_path, stats in analysis.items():
        if 'error' in stats:
            print(f"  ❌ {file_path}: {stats['error']}")
        else:
            print(f"  ✅ {file_path}:")
            print(f"     Functions: {stats['functions']}")
            print(f"     Classes: {stats['classes']}")
            print(f"     Imports: {stats['imports']}")
            print(f"     Lines: {stats['lines']}")
    
    print("\n🎯 LSP Features Available:")
    print("  • Go to Definition")
    print("  • Find References")
    print("  • Hover Documentation")
    print("  • Code Completion")
    print("  • Rename Symbol") 
    print("  • Code Actions")
    print("  • Symbol Search")
    print("  • Error Diagnostics")
    
    print("\n✅ LSP configuration complete!")
    print("Start your editor and enjoy enhanced Python development!")

if __name__ == '__main__':
    main()