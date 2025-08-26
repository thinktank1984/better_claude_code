#!/usr/bin/env python3
"""
LSP API Server with Swagger Documentation
Complete REST API for Language Server Protocol functionality
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import subprocess
import json
import time
from pathlib import Path
import uvicorn

# Import our LSP modules
from lsp_daemon import LSPDaemon
from query_lsp import LSPQueryEngine
from lsp_cli import LSPAnalyzer

# Initialize FastAPI app
app = FastAPI(
    title="Language Server Protocol API",
    description="""
    Complete REST API for Language Server Protocol functionality for code analysis projects.
    
    This API provides all LSP features including:
    - Server management and lifecycle
    - Code navigation and refactoring
    - Symbol search and analysis
    - Project structure analysis
    - Configuration management
    
    Project path is configurable via --project-path parameter.
    No authentication required - ready for development use.
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Global variables for components - will be initialized in main
lsp_daemon = None
query_engine = None
analyzer = None
project_root = None

# Store initialization parameters
_init_project_path = None

@app.on_event("startup")
async def startup_event():
    """Initialize components on startup"""
    initialize_components(_init_project_path)

# Pydantic models for API
class ServerStatus(BaseModel):
    """LSP server status response"""
    installed: bool = Field(..., description="Whether LSP server is installed")
    running: bool = Field(..., description="Whether LSP server is running")
    pid: Optional[int] = Field(None, description="Process ID if running")
    host: Optional[str] = Field(None, description="Server host if running")
    port: Optional[int] = Field(None, description="Server port if running")
    uptime: Optional[float] = Field(None, description="Server uptime in seconds")

class ServerConfig(BaseModel):
    """LSP server configuration"""
    host: str = Field("127.0.0.1", description="Server bind address")
    port: int = Field(2087, description="Server bind port")
    verbose: bool = Field(False, description="Enable verbose logging")

class QueryRequest(BaseModel):
    """Query request parameters"""
    query: str = Field(..., description="Search query string")
    limit: int = Field(20, description="Maximum number of results")

class SearchResult(BaseModel):
    """Search result item"""
    type: str = Field(..., description="Result type (function, class, file, content)")
    name: Optional[str] = Field(None, description="Symbol name")
    file: str = Field(..., description="File name")
    line: Optional[int] = Field(None, description="Line number")
    location: str = Field(..., description="File:line location")
    definition: Optional[str] = Field(None, description="Code definition")
    docstring: Optional[str] = Field(None, description="Documentation string")
    content: Optional[str] = Field(None, description="Line content")

class ProjectAnalysis(BaseModel):
    """Project analysis results"""
    project_root: str = Field(..., description="Project root directory")
    python_files: List[Dict[str, Any]] = Field(..., description="Python file details")
    total_lines: int = Field(..., description="Total lines of code")
    functions: int = Field(..., description="Total number of functions")
    classes: int = Field(..., description="Total number of classes")
    imports: int = Field(..., description="Total number of imports")
    lsp_features: List[str] = Field(..., description="Available LSP features")

class FileSymbols(BaseModel):
    """File symbols response"""
    file: str = Field(..., description="File name")
    functions: List[Dict[str, Any]] = Field(..., description="Functions in file")
    classes: List[Dict[str, Any]] = Field(..., description="Classes in file")
    imports: List[str] = Field(..., description="Import statements")

# Server Management Endpoints
@app.get("/", summary="API Information")
async def root():
    """Get API information and available endpoints"""
    return {
        "message": "Language Server Protocol API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "features": [
            "Server Management", 
            "Code Navigation",
            "Symbol Search",
            "Project Analysis",
            "Configuration"
        ]
    }

@app.get("/server/status", response_model=ServerStatus, summary="Get Server Status")
async def get_server_status():
    """Get the current status of the LSP server"""
    status = lsp_daemon.get_status()
    return ServerStatus(
        installed=project_root.joinpath(".venv/bin/pylsp").exists(),
        running=status["running"],
        pid=status.get("pid"),
        host=status.get("host"),
        port=status.get("port"),
        uptime=status.get("uptime")
    )

@app.post("/server/start", summary="Start LSP Server")
async def start_server(config: ServerConfig = ServerConfig()):
    """Start the LSP server with specified configuration"""
    try:
        success = lsp_daemon.start_daemon(config.host, config.port, config.verbose)
        if success:
            return {"message": f"LSP server started on {config.host}:{config.port}"}
        else:
            raise HTTPException(status_code=500, detail="Failed to start LSP server")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/server/stop", summary="Stop LSP Server")
async def stop_server():
    """Stop the running LSP server"""
    try:
        success = lsp_daemon.stop_daemon()
        if success:
            return {"message": "LSP server stopped"}
        else:
            raise HTTPException(status_code=500, detail="Failed to stop LSP server")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/server/restart", summary="Restart LSP Server")
async def restart_server(config: ServerConfig = ServerConfig()):
    """Restart the LSP server with specified configuration"""
    try:
        # Stop first
        lsp_daemon.stop_daemon()
        time.sleep(1)
        
        # Start with new config
        success = lsp_daemon.start_daemon(config.host, config.port, config.verbose)
        if success:
            return {"message": f"LSP server restarted on {config.host}:{config.port}"}
        else:
            raise HTTPException(status_code=500, detail="Failed to restart LSP server")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/server/install", summary="Install LSP Server")
async def install_server():
    """Install LSP server and dependencies"""
    try:
        # Run installation via subprocess
        cmd = ["uv", "pip", "install", "python-lsp-server[all]", "python-lsp-ruff", "python-lsp-black"]
        result = subprocess.run(cmd, cwd=project_root, capture_output=True, text=True)
        
        if result.returncode == 0:
            return {"message": "LSP server installed successfully"}
        else:
            raise HTTPException(status_code=500, detail=f"Installation failed: {result.stderr}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Query and Search Endpoints
@app.get("/query/functions", response_model=List[SearchResult], summary="Search Functions")
async def search_functions(q: str, limit: int = 20):
    """Search for functions matching the query string"""
    try:
        results = query_engine.search_functions(q)
        return [
            SearchResult(
                type="function",
                name=r["name"],
                file=r["file"],
                line=r["line"],
                location=r["location"],
                definition=r["definition"],
                docstring=r["docstring"]
            ) for r in results[:limit]
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/query/classes", response_model=List[SearchResult], summary="Search Classes")
async def search_classes(q: str, limit: int = 20):
    """Search for classes matching the query string"""
    try:
        results = query_engine.search_classes(q)
        return [
            SearchResult(
                type="class",
                name=r["name"],
                file=r["file"],
                line=r["line"],
                location=r["location"],
                definition=r["definition"],
                docstring=r["docstring"]
            ) for r in results[:limit]
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/query/files", response_model=List[SearchResult], summary="Search Files")
async def search_files(q: str, limit: int = 20):
    """Search for files matching the query string"""
    try:
        results = query_engine.search_files(q)
        return [
            SearchResult(
                type="file",
                name=r["name"],
                file=r["name"],
                location=r["path"]
            ) for r in results[:limit]
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/query/content", response_model=List[SearchResult], summary="Search Content")
async def search_content(q: str, limit: int = 20):
    """Search for content/text matching the query string"""
    try:
        results = query_engine.search_content(q)
        return [
            SearchResult(
                type="content",
                file=r["file"],
                line=r["line"],
                location=r["location"],
                content=r["content"]
            ) for r in results[:limit]
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/query/references", response_model=List[SearchResult], summary="Find References")
async def find_references(symbol: str, limit: int = 20):
    """Find all references to a symbol across the project"""
    try:
        results = query_engine.find_references(symbol)
        return [
            SearchResult(
                type="reference",
                file=r["file"],
                line=r["line"],
                location=r["location"],
                content=r["content"]
            ) for r in results[:limit]
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/query/symbols/{filename}", response_model=FileSymbols, summary="Get File Symbols")
async def get_file_symbols(filename: str):
    """Get all symbols (functions, classes, imports) in a specific file"""
    try:
        symbols = query_engine.get_file_symbols(filename)
        if not symbols:
            raise HTTPException(status_code=404, detail=f"File {filename} not found")
        
        return FileSymbols(**symbols)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/query/all", response_model=Dict[str, List[SearchResult]], summary="Search Everything")
async def search_all(q: str, limit: int = 5):
    """Search all types (functions, classes, files, content) for the query"""
    try:
        results = {
            "functions": [],
            "classes": [],
            "files": [],
            "content": []
        }
        
        # Search functions
        func_results = query_engine.search_functions(q)
        results["functions"] = [
            SearchResult(
                type="function",
                name=r["name"],
                file=r["file"],
                line=r["line"],
                location=r["location"],
                definition=r["definition"],
                docstring=r["docstring"]
            ) for r in func_results[:limit]
        ]
        
        # Search classes
        class_results = query_engine.search_classes(q)
        results["classes"] = [
            SearchResult(
                type="class",
                name=r["name"],
                file=r["file"],
                line=r["line"],
                location=r["location"],
                definition=r["definition"],
                docstring=r["docstring"]
            ) for r in class_results[:limit]
        ]
        
        # Search files
        file_results = query_engine.search_files(q)
        results["files"] = [
            SearchResult(
                type="file",
                name=r["name"],
                file=r["name"],
                location=r["path"]
            ) for r in file_results[:limit]
        ]
        
        # Search content
        content_results = query_engine.search_content(q)
        results["content"] = [
            SearchResult(
                type="content",
                file=r["file"],
                line=r["line"],
                location=r["location"],
                content=r["content"]
            ) for r in content_results[:limit]
        ]
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Project Analysis Endpoints
@app.get("/analysis/project", response_model=ProjectAnalysis, summary="Analyze Project")
async def analyze_project():
    """Get comprehensive project analysis"""
    try:
        analysis = analyzer.analyze_project()
        return ProjectAnalysis(**analysis)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analysis/files", summary="List All Python Files")
async def list_files():
    """Get list of all Python files in the project"""
    try:
        files = []
        for py_file in project_root.glob("*.py"):
            if not py_file.name.startswith('.'):
                files.append({
                    "name": py_file.name,
                    "path": str(py_file),
                    "size": py_file.stat().st_size
                })
        return {"files": files}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analysis/stats", summary="Get Project Statistics")
async def get_stats():
    """Get quick project statistics"""
    try:
        analysis = analyzer.analyze_project()
        return {
            "total_files": len(analysis["python_files"]),
            "total_lines": analysis["total_lines"],
            "total_functions": analysis["functions"],
            "total_classes": analysis["classes"],
            "total_imports": analysis["imports"],
            "largest_file": max(analysis["python_files"], key=lambda x: x["lines"])["file"] if analysis["python_files"] else None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Testing Endpoints
@app.post("/test/server", summary="Test LSP Server")
async def test_server():
    """Test LSP server functionality"""
    try:
        # Check if server is running
        status = lsp_daemon.get_status()
        if not status["running"]:
            raise HTTPException(status_code=503, detail="LSP server not running")
        
        # Run basic tests
        results = analyzer.test_lsp_features(
            status.get("host", "127.0.0.1"),
            status.get("port", 2087)
        )
        
        return {"test_results": results}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/test/features", summary="Test All Features")
async def test_features():
    """Test all LSP features"""
    try:
        # Run feature tests
        cmd = ["python3", "test_lsp_features.py"]
        result = subprocess.run(cmd, cwd=project_root, capture_output=True, text=True)
        
        return {
            "success": result.returncode == 0,
            "output": result.stdout,
            "errors": result.stderr
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Configuration Endpoints
@app.get("/config/current", summary="Get Current Configuration")
async def get_config():
    """Get current LSP configuration"""
    try:
        config_file = project_root / ".pylsp.json"
        if config_file.exists():
            with open(config_file) as f:
                config = json.load(f)
            return config
        else:
            return {"message": "No configuration file found"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/config/update", summary="Update Configuration")
async def update_config(config: Dict[str, Any]):
    """Update LSP configuration"""
    try:
        config_file = project_root / ".pylsp.json"
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        return {"message": "Configuration updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/config/vscode", summary="Generate VS Code Configuration")
async def generate_vscode_config():
    """Generate VS Code settings for LSP"""
    try:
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
        
        # Save to .vscode/settings.json
        vscode_dir = project_root / ".vscode"
        vscode_dir.mkdir(exist_ok=True)
        
        settings_file = vscode_dir / "settings.json"
        with open(settings_file, 'w') as f:
            json.dump(settings, f, indent=2)
        
        return {
            "message": "VS Code configuration generated",
            "file": str(settings_file),
            "settings": settings
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Health check endpoint
@app.get("/health", summary="Health Check")
async def health_check():
    """API health check"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "project_root": str(project_root),
        "api_version": "1.0.0"
    }

def initialize_components(project_path: str = None):
    """Initialize LSP components with specified project path"""
    global lsp_daemon, query_engine, analyzer, project_root
    
    if project_path:
        project_root = Path(project_path)
    else:
        # Default to code_analysis_folder in the parent directory of this script
        script_dir = Path(__file__).parent
        project_root = script_dir / "code_analysis_folder"
    
    if not project_root.exists():
        print(f"⚠️ Warning: Project path {project_root} does not exist")
    
    print(f"📁 Analyzing project: {project_root}")
    
    lsp_daemon = LSPDaemon(project_root)
    query_engine = LSPQueryEngine(project_root)
    analyzer = LSPAnalyzer(project_root)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="LSP API Server")
    parser.add_argument("--project-path", "-p", help="Path to project to analyze")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload")
    
    args = parser.parse_args()
    
    # Store project path for startup event
    _init_project_path = args.project_path
    
    print(f"🚀 Starting LSP API Server")
    print(f"📡 API will be available at: http://{args.host}:{args.port}")
    print(f"📚 Swagger docs at: http://{args.host}:{args.port}/docs")
    print(f"📖 ReDoc at: http://{args.host}:{args.port}/redoc")
    
    uvicorn.run(
        "lsp_api:app",
        host=args.host,
        port=args.port,
        reload=args.reload
    )