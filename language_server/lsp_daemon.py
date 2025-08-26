#!/usr/bin/env python3
"""
LSP Daemon Manager
Simple daemon for managing LSP server processes
"""

import os
import sys
import json
import signal
import subprocess
import time
from pathlib import Path
from typing import Dict, Optional

class LSPDaemon:
    """LSP server daemon manager"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.pid_file = project_root / ".lsp_server.pid"
        self.venv_path = project_root / ".venv"
        self.pylsp_path = self.venv_path / "bin" / "pylsp"
    
    def start_daemon(self, host: str = "127.0.0.1", port: int = 2087, 
                    verbose: bool = False) -> bool:
        """Start LSP server as daemon"""
        if self.is_running():
            print(f"⚠️ LSP server already running (PID: {self.get_pid()})")
            return False
        
        if not self.pylsp_path.exists():
            print("❌ LSP server not installed")
            return False
        
        # Prepare command
        cmd = [str(self.pylsp_path), "--tcp", "--host", host, "--port", str(port)]
        if verbose:
            cmd.append("-v")
        
        try:
            # Start process in background
            process = subprocess.Popen(
                cmd,
                cwd=self.project_root,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True  # Detach from parent
            )
            
            # Save PID
            with open(self.pid_file, 'w') as f:
                json.dump({
                    "pid": process.pid,
                    "host": host,
                    "port": port,
                    "started_at": time.time()
                }, f)
            
            # Give server time to start
            time.sleep(2)
            
            if process.poll() is None:
                print(f"✅ LSP daemon started on {host}:{port} (PID: {process.pid})")
                return True
            else:
                print("❌ LSP daemon failed to start")
                self.cleanup_pid_file()
                return False
                
        except Exception as e:
            print(f"❌ Failed to start daemon: {e}")
            return False
    
    def stop_daemon(self) -> bool:
        """Stop LSP server daemon"""
        if not self.is_running():
            print("ℹ️ No LSP daemon running")
            self.cleanup_pid_file()
            return True
        
        pid = self.get_pid()
        if not pid:
            return False
        
        try:
            # Send TERM signal
            os.kill(pid, signal.SIGTERM)
            
            # Wait for graceful shutdown
            for _ in range(10):
                if not self.is_process_running(pid):
                    break
                time.sleep(0.5)
            
            # Force kill if still running
            if self.is_process_running(pid):
                print("⚠️ Force killing LSP daemon...")
                os.kill(pid, signal.SIGKILL)
                time.sleep(1)
            
            self.cleanup_pid_file()
            print("✅ LSP daemon stopped")
            return True
            
        except ProcessLookupError:
            print("ℹ️ LSP daemon already stopped")
            self.cleanup_pid_file()
            return True
        except Exception as e:
            print(f"❌ Failed to stop daemon: {e}")
            return False
    
    def get_status(self) -> Dict:
        """Get daemon status"""
        if not self.pid_file.exists():
            return {"running": False}
        
        try:
            with open(self.pid_file) as f:
                data = json.load(f)
            
            pid = data.get("pid")
            if pid and self.is_process_running(pid):
                return {
                    "running": True,
                    "pid": pid,
                    "host": data.get("host", "unknown"),
                    "port": data.get("port", "unknown"),
                    "uptime": time.time() - data.get("started_at", 0)
                }
        except Exception:
            pass
        
        # Clean up stale PID file
        self.cleanup_pid_file()
        return {"running": False}
    
    def is_running(self) -> bool:
        """Check if daemon is running"""
        return self.get_status()["running"]
    
    def get_pid(self) -> Optional[int]:
        """Get daemon PID"""
        status = self.get_status()
        return status.get("pid")
    
    def is_process_running(self, pid: int) -> bool:
        """Check if process is running"""
        try:
            os.kill(pid, 0)  # Signal 0 checks if process exists
            return True
        except (OSError, ProcessLookupError):
            return False
    
    def cleanup_pid_file(self):
        """Remove PID file"""
        if self.pid_file.exists():
            self.pid_file.unlink()


def main():
    """Simple daemon CLI"""
    import argparse
    
    parser = argparse.ArgumentParser(description="LSP Daemon Manager")
    parser.add_argument("--project-path", "-p", help="Path to project to analyze")
    parser.add_argument("action", choices=["start", "stop", "status", "restart"])
    parser.add_argument("--host", default="127.0.0.1", help="Server host")
    parser.add_argument("--port", type=int, default=2087, help="Server port")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose mode")
    
    args = parser.parse_args()
    
    # Determine project root
    if args.project_path:
        project_root = Path(args.project_path)
    else:
        # Default to code_analysis_folder in current directory
        project_root = Path.cwd() / "code_analysis_folder"
    
    daemon = LSPDaemon(project_root)
    
    if args.action == "start":
        daemon.start_daemon(args.host, args.port, args.verbose)
    elif args.action == "stop":
        daemon.stop_daemon()
    elif args.action == "status":
        status = daemon.get_status()
        if status["running"]:
            uptime = int(status["uptime"])
            print(f"✅ LSP daemon running")
            print(f"  PID: {status['pid']}")
            print(f"  Address: {status['host']}:{status['port']}")
            print(f"  Uptime: {uptime}s")
        else:
            print("❌ LSP daemon not running")
    elif args.action == "restart":
        daemon.stop_daemon()
        time.sleep(1)
        daemon.start_daemon(args.host, args.port, args.verbose)


if __name__ == "__main__":
    main()