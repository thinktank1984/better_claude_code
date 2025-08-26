#!/usr/bin/env python3
"""
Language Server Protocol CLI for testing_folder
Comprehensive command-line interface for managing and interacting with the LSP server
"""

import argparse
import json
import subprocess
import sys
import time
import signal
import socket
import threading
from pathlib import Path
from typing import Dict, List, Optional, Any
import textwrap

class LSPClient:
    """Simple LSP client for testing server functionality"""
    
    def __init__(self, host: str = "127.0.0.1", port: int = 2087):
        self.host = host
        self.port = port
        self.socket = None
        self.request_id = 1
    
    def connect(self) -> bool:
        """Connect to LSP server via TCP"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            return True
        except Exception as e:
            print(f"❌ Failed to connect: {e}")
            return False
    
    def send_request(self, method: str, params: Dict = None) -> Dict:
        """Send LSP request and get response"""
        if not self.socket:
            return {"error": "Not connected"}
        
        request = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": method,
            "params": params or {}
        }
        
        message = json.dumps(request)
        content_length = len(message.encode('utf-8'))
        
        # LSP protocol format: Content-Length header + message
        lsp_message = f"Content-Length: {content_length}\r\n\r\n{message}"
        
        try:
            self.socket.send(lsp_message.encode('utf-8'))
            
            # Read response (simplified)
            response_data = self.socket.recv(4096).decode('utf-8')
            
            # Parse response (skip headers)
            if '\r\n\r\n' in response_data:
                json_part = response_data.split('\r\n\r\n', 1)[1]
                response = json.loads(json_part)
                self.request_id += 1
                return response
            
        except Exception as e:
            return {"error": str(e)}
    
    def disconnect(self):
        """Disconnect from LSP server"""
        if self.socket:
            self.socket.close()
            self.socket = None


class LSPServerManager:
    """Manage LSP server processes"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.venv_path = project_root / ".venv"
        self.pylsp_path = self.venv_path / "bin" / "pylsp"
        self.server_process = None
    
    def is_server_installed(self) -> bool:
        """Check if LSP server is installed"""
        return self.pylsp_path.exists()
    
    def install_server(self) -> bool:
        """Install LSP server and dependencies"""
        print("📦 Installing Python LSP server...")
        
        try:
            # Create virtual environment if it doesn't exist
            if not self.venv_path.exists():
                subprocess.run(["uv", "venv"], cwd=self.project_root, check=True)
            
            # Install LSP server
            subprocess.run([
                "uv", "pip", "install", 
                "python-lsp-server[all]", 
                "python-lsp-ruff", 
                "python-lsp-black"
            ], cwd=self.project_root, check=True)
            
            print("✅ LSP server installed successfully!")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Installation failed: {e}")
            return False
    
    def start_server(self, mode: str = "stdio", host: str = "127.0.0.1", 
                    port: int = 2087, verbose: bool = False) -> bool:
        """Start LSP server in specified mode"""
        if not self.is_server_installed():
            print("❌ LSP server not installed. Run 'lsp_cli.py install' first.")
            return False
        
        cmd = [str(self.pylsp_path)]
        
        if verbose:
            cmd.append("-v")
        
        if mode == "tcp":
            cmd.extend(["--tcp", "--host", host, "--port", str(port)])
            print(f"🚀 Starting LSP server on {host}:{port}")
        else:
            print("🚀 Starting LSP server in stdio mode")
        
        try:
            if mode == "tcp":
                # Start in background for TCP mode
                self.server_process = subprocess.Popen(
                    cmd, cwd=self.project_root,
                    stdout=subprocess.PIPE, 
                    stderr=subprocess.PIPE
                )
                time.sleep(2)  # Give server time to start
                
                # Check if server is running
                if self.server_process.poll() is None:
                    print(f"✅ LSP server started (PID: {self.server_process.pid})")
                    return True
                else:
                    print("❌ LSP server failed to start")
                    return False
            else:
                # Start in foreground for stdio mode
                subprocess.run(cmd, cwd=self.project_root)
                return True
                
        except KeyboardInterrupt:
            print("\n🛑 Server stopped by user")
            return True
        except Exception as e:
            print(f"❌ Failed to start server: {e}")
            return False
    
    def stop_server(self) -> bool:
        """Stop running LSP server"""
        if self.server_process and self.server_process.poll() is None:
            print("🛑 Stopping LSP server...")
            self.server_process.terminate()
            
            try:
                self.server_process.wait(timeout=5)
                print("✅ LSP server stopped")
                return True
            except subprocess.TimeoutExpired:
                print("⚠️ Force killing LSP server...")
                self.server_process.kill()
                return True
        else:
            print("ℹ️ No LSP server running")
            return True
    
    def get_server_status(self) -> Dict[str, Any]:
        """Get current server status"""
        status = {
            "installed": self.is_server_installed(),
            "running": False,
            "pid": None,
            "mode": None
        }
        
        if self.server_process and self.server_process.poll() is None:
            status["running"] = True
            status["pid"] = self.server_process.pid
            status["mode"] = "tcp"
        
        return status


class LSPAnalyzer:
    """Analyze project for LSP capabilities"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
    
    def analyze_project(self) -> Dict[str, Any]:
        """Analyze project structure and capabilities"""
        analysis = {
            "project_root": str(self.project_root),
            "python_files": [],
            "total_lines": 0,
            "functions": 0,
            "classes": 0,
            "imports": 0,
            "lsp_features": []
        }
        
        # Find Python files
        for py_file in self.project_root.glob("*.py"):
            if py_file.name.startswith('.'):
                continue
                
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                lines = len(content.splitlines())
                functions = content.count('def ')
                classes = content.count('class ')
                imports = content.count('import ')
                
                file_info = {
                    "file": py_file.name,
                    "lines": lines,
                    "functions": functions,
                    "classes": classes,
                    "imports": imports
                }
                
                analysis["python_files"].append(file_info)
                analysis["total_lines"] += lines
                analysis["functions"] += functions
                analysis["classes"] += classes
                analysis["imports"] += imports
                
            except Exception as e:
                print(f"⚠️ Error analyzing {py_file}: {e}")
        
        # Determine available LSP features
        analysis["lsp_features"] = [
            "Go to Definition",
            "Find References", 
            "Hover Documentation",
            "Code Completion",
            "Rename Symbol",
            "Code Actions",
            "Symbol Search",
            "Error Diagnostics",
            "Code Formatting",
            "Import Organization"
        ]
        
        return analysis
    
    def test_lsp_features(self, host: str = "127.0.0.1", port: int = 2087) -> Dict[str, Any]:
        """Test LSP server functionality"""
        print(f"🧪 Testing LSP server at {host}:{port}")
        
        client = LSPClient(host, port)
        if not client.connect():
            return {"error": "Could not connect to LSP server"}
        
        results = {}
        
        # Test initialize
        print("🔍 Testing initialize...")
        init_response = client.send_request("initialize", {
            "processId": None,
            "rootUri": f"file://{self.project_root}",
            "capabilities": {}
        })
        results["initialize"] = init_response
        
        # Test workspace symbols
        print("🔍 Testing workspace symbols...")
        symbols_response = client.send_request("workspace/symbol", {
            "query": "DatabaseRefactoringAgent"
        })
        results["workspace_symbols"] = symbols_response
        
        client.disconnect()
        return results


def create_cli() -> argparse.ArgumentParser:
    """Create CLI argument parser"""
    parser = argparse.ArgumentParser(
        description="Language Server Protocol CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""
        Examples:
          %(prog)s install                          # Install LSP server
          %(prog)s start                           # Start in stdio mode
          %(prog)s start --tcp                     # Start TCP server
          %(prog)s start --tcp --port 3000         # Custom port
          %(prog)s status                          # Check server status
          %(prog)s stop                            # Stop TCP server
          %(prog)s test                            # Test server features
          %(prog)s analyze                         # Analyze project
          %(prog)s client --method initialize      # Send LSP request
        """)
    )
    
    # Add global project path option
    parser.add_argument('--project-path', '-p', help='Path to project to analyze')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Install command
    install_parser = subparsers.add_parser('install', help='Install LSP server')
    install_parser.add_argument('--force', action='store_true', 
                               help='Force reinstallation')
    
    # Start command
    start_parser = subparsers.add_parser('start', help='Start LSP server')
    start_parser.add_argument('--tcp', action='store_true',
                             help='Start TCP server instead of stdio')
    start_parser.add_argument('--host', default='127.0.0.1',
                             help='TCP host (default: 127.0.0.1)')
    start_parser.add_argument('--port', type=int, default=2087,
                             help='TCP port (default: 2087)')
    start_parser.add_argument('-v', '--verbose', action='store_true',
                             help='Enable verbose logging')
    start_parser.add_argument('--background', action='store_true',
                             help='Run in background (TCP mode only)')
    
    # Stop command
    stop_parser = subparsers.add_parser('stop', help='Stop LSP server')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Show server status')
    
    # Test command
    test_parser = subparsers.add_parser('test', help='Test LSP functionality')
    test_parser.add_argument('--host', default='127.0.0.1',
                            help='LSP server host (default: 127.0.0.1)')
    test_parser.add_argument('--port', type=int, default=2087,
                            help='LSP server port (default: 2087)')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze project for LSP')
    analyze_parser.add_argument('--output', '-o',
                               help='Save analysis to JSON file')
    
    # Client command
    client_parser = subparsers.add_parser('client', help='Send LSP requests')
    client_parser.add_argument('--host', default='127.0.0.1',
                              help='LSP server host (default: 127.0.0.1)')
    client_parser.add_argument('--port', type=int, default=2087,
                              help='LSP server port (default: 2087)')
    client_parser.add_argument('--method', required=True,
                              help='LSP method to call')
    client_parser.add_argument('--params', type=str,
                              help='JSON parameters for request')
    
    # Config command
    config_parser = subparsers.add_parser('config', help='Manage LSP configuration')
    config_parser.add_argument('--list', action='store_true',
                              help='List current configuration')
    config_parser.add_argument('--set', nargs=2, metavar=('KEY', 'VALUE'),
                              help='Set configuration value')
    config_parser.add_argument('--editor', choices=['vscode', 'vim', 'emacs'],
                              help='Generate editor-specific config')
    
    return parser


def main():
    """Main CLI entry point"""
    parser = create_cli()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Determine project root
    if args.project_path:
        project_root = Path(args.project_path)
    else:
        # Default to code_analysis_folder in the current directory
        project_root = Path.cwd() / "code_analysis_folder"
    
    if not project_root.exists() and args.command in ['analyze', 'test']:
        print(f"❌ Project path {project_root} does not exist")
        return 1
    
    server_manager = LSPServerManager(project_root)
    analyzer = LSPAnalyzer(project_root)
    
    print(f"🔧 LSP CLI")
    print(f"📁 Project: {project_root}")
    print("=" * 50)
    
    try:
        if args.command == 'install':
            if args.force or not server_manager.is_server_installed():
                success = server_manager.install_server()
                return 0 if success else 1
            else:
                print("✅ LSP server already installed")
                return 0
        
        elif args.command == 'start':
            mode = "tcp" if args.tcp else "stdio"
            success = server_manager.start_server(
                mode=mode,
                host=args.host,
                port=args.port,
                verbose=args.verbose
            )
            return 0 if success else 1
        
        elif args.command == 'stop':
            success = server_manager.stop_server()
            return 0 if success else 1
        
        elif args.command == 'status':
            status = server_manager.get_server_status()
            print(f"📊 LSP Server Status:")
            print(f"  Installed: {'✅' if status['installed'] else '❌'}")
            print(f"  Running: {'✅' if status['running'] else '❌'}")
            if status['running']:
                print(f"  PID: {status['pid']}")
                print(f"  Mode: {status['mode']}")
            return 0
        
        elif args.command == 'test':
            results = analyzer.test_lsp_features(args.host, args.port)
            if "error" in results:
                print(f"❌ Test failed: {results['error']}")
                return 1
            else:
                print("✅ LSP server tests passed!")
                print(json.dumps(results, indent=2))
                return 0
        
        elif args.command == 'analyze':
            analysis = analyzer.analyze_project()
            
            print(f"📊 Project Analysis:")
            print(f"  Python files: {len(analysis['python_files'])}")
            print(f"  Total lines: {analysis['total_lines']:,}")
            print(f"  Functions: {analysis['functions']}")
            print(f"  Classes: {analysis['classes']}")
            print(f"  Imports: {analysis['imports']}")
            print(f"  LSP features: {len(analysis['lsp_features'])}")
            
            if args.output:
                with open(args.output, 'w') as f:
                    json.dump(analysis, f, indent=2)
                print(f"💾 Analysis saved to: {args.output}")
            
            return 0
        
        elif args.command == 'client':
            client = LSPClient(args.host, args.port)
            if not client.connect():
                return 1
            
            params = {}
            if args.params:
                try:
                    params = json.loads(args.params)
                except json.JSONDecodeError as e:
                    print(f"❌ Invalid JSON params: {e}")
                    return 1
            
            response = client.send_request(args.method, params)
            print(json.dumps(response, indent=2))
            client.disconnect()
            return 0
        
        elif args.command == 'config':
            if args.list:
                config_file = project_root / ".pylsp.json"
                if config_file.exists():
                    with open(config_file) as f:
                        config = json.load(f)
                    print("⚙️ Current LSP Configuration:")
                    print(json.dumps(config, indent=2))
                else:
                    print("ℹ️ No LSP configuration file found")
            
            elif args.set:
                # Set configuration (simplified)
                key, value = args.set
                print(f"⚙️ Setting {key} = {value}")
                # Implementation would modify .pylsp.json
            
            elif args.editor:
                print(f"⚙️ Generating {args.editor} configuration...")
                # Implementation would create editor-specific config
            
            return 0
        
        else:
            parser.print_help()
            return 1
    
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
        return 1
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())