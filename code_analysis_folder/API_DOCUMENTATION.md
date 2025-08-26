# LSP API Documentation

Complete REST API with Swagger documentation for Language Server Protocol functionality.

## 🚀 Quick Start

```bash
# Start the API server
./start_api.sh

# Or manually
source .venv/bin/activate
python3 lsp_api.py --host 0.0.0.0 --port 8000
```

**Access Points:**
- **API Base**: `http://localhost:8000`
- **Swagger UI**: `http://localhost:8000/docs` 
- **ReDoc**: `http://localhost:8000/redoc`

## 📋 API Endpoints Overview

### 🔧 Server Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/server/status` | Get LSP server status |
| POST | `/server/start` | Start LSP server |
| POST | `/server/stop` | Stop LSP server |
| POST | `/server/restart` | Restart LSP server |
| POST | `/server/install` | Install LSP dependencies |

### 🔍 Query & Search
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/query/functions` | Search functions |
| GET | `/query/classes` | Search classes |
| GET | `/query/files` | Search files |
| GET | `/query/content` | Search content/text |
| GET | `/query/references` | Find symbol references |
| GET | `/query/symbols/{filename}` | Get file symbols |
| GET | `/query/all` | Search everything |

### 📊 Project Analysis
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/analysis/project` | Complete project analysis |
| GET | `/analysis/files` | List all Python files |
| GET | `/analysis/stats` | Get project statistics |

### 🧪 Testing
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/test/server` | Test LSP server functionality |
| POST | `/test/features` | Test all LSP features |

### ⚙️ Configuration
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/config/current` | Get current configuration |
| POST | `/config/update` | Update configuration |
| GET | `/config/vscode` | Generate VS Code config |

### 🏥 Health
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information |
| GET | `/health` | Health check |

## 📝 Detailed API Usage

### Server Management

#### Start LSP Server
```bash
curl -X POST "http://localhost:8000/server/start" \
  -H "Content-Type: application/json" \
  -d '{
    "host": "127.0.0.1",
    "port": 2087,
    "verbose": false
  }'
```

#### Get Server Status
```bash
curl "http://localhost:8000/server/status"
```

Response:
```json
{
  "installed": true,
  "running": true,
  "pid": 12345,
  "host": "127.0.0.1",
  "port": 2087,
  "uptime": 300.5
}
```

### Query & Search

#### Search Functions
```bash
curl "http://localhost:8000/query/functions?q=analyze&limit=5"
```

Response:
```json
[
  {
    "type": "function",
    "name": "analyze_database_schema",
    "file": "database_refactoring_agent.py",
    "line": 295,
    "location": "database_refactoring_agent.py:295",
    "definition": "def analyze_database_schema(self, connection_string: str):",
    "docstring": "Analyze the complete database schema"
  }
]
```

#### Search Classes
```bash
curl "http://localhost:8000/query/classes?q=Agent&limit=5"
```

#### Find References
```bash
curl "http://localhost:8000/query/references?symbol=DatabaseRefactoringAgent&limit=10"
```

#### Search Everything
```bash
curl "http://localhost:8000/query/all?q=migration&limit=3"
```

Response:
```json
{
  "functions": [...],
  "classes": [...],
  "files": [...],
  "content": [...]
}
```

### Project Analysis

#### Get Project Analysis
```bash
curl "http://localhost:8000/analysis/project"
```

Response:
```json
{
  "project_root": "/path/to/testing_folder",
  "python_files": [
    {
      "file": "database_refactoring_agent.py",
      "lines": 4348,
      "functions": 74,
      "classes": 1,
      "imports": 44
    }
  ],
  "total_lines": 6312,
  "functions": 147,
  "classes": 14,
  "imports": 103,
  "lsp_features": [
    "Go to Definition",
    "Find References",
    "Code Completion",
    "..."
  ]
}
```

#### Get Project Statistics
```bash
curl "http://localhost:8000/analysis/stats"
```

### Testing

#### Test LSP Server
```bash
curl -X POST "http://localhost:8000/test/server"
```

#### Test All Features
```bash
curl -X POST "http://localhost:8000/test/features"
```

### Configuration

#### Get Current Configuration
```bash
curl "http://localhost:8000/config/current"
```

#### Update Configuration
```bash
curl -X POST "http://localhost:8000/config/update" \
  -H "Content-Type: application/json" \
  -d '{
    "plugins": {
      "flake8": {"enabled": true, "maxLineLength": 100},
      "rope_completion": {"enabled": true}
    }
  }'
```

#### Generate VS Code Configuration
```bash
curl "http://localhost:8000/config/vscode"
```

## 🎯 Integration Examples

### Python Client
```python
import requests

# Start LSP server
response = requests.post("http://localhost:8000/server/start")
print(response.json())

# Search for functions
response = requests.get("http://localhost:8000/query/functions", 
                       params={"q": "analyze", "limit": 5})
functions = response.json()

for func in functions:
    print(f"Function: {func['name']} in {func['location']}")

# Get project analysis
response = requests.get("http://localhost:8000/analysis/project")
analysis = response.json()
print(f"Project has {analysis['total_lines']} lines of code")
```

### JavaScript Client
```javascript
// Start LSP server
const startServer = async () => {
  const response = await fetch('http://localhost:8000/server/start', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      host: '127.0.0.1',
      port: 2087,
      verbose: false
    })
  });
  return response.json();
};

// Search functions
const searchFunctions = async (query) => {
  const response = await fetch(`http://localhost:8000/query/functions?q=${query}&limit=10`);
  return response.json();
};

// Usage
startServer().then(() => {
  searchFunctions('analyze').then(functions => {
    console.log('Found functions:', functions);
  });
});
```

### Curl Examples
```bash
# Complete workflow
# 1. Check health
curl "http://localhost:8000/health"

# 2. Get server status
curl "http://localhost:8000/server/status"

# 3. Start server if needed
curl -X POST "http://localhost:8000/server/start"

# 4. Search for database-related functions
curl "http://localhost:8000/query/functions?q=database&limit=5"

# 5. Find all references to a class
curl "http://localhost:8000/query/references?symbol=FormMigrationTool"

# 6. Get complete project analysis
curl "http://localhost:8000/analysis/project"

# 7. Test functionality
curl -X POST "http://localhost:8000/test/server"
```

## 🔒 Security Notes

- **No Authentication**: API runs without authentication (development mode)
- **Local Access**: Designed for local development use
- **File Access**: API can read/modify files in project directory
- **Process Control**: Can start/stop system processes

For production use, consider adding:
- Authentication/authorization
- Rate limiting
- Input validation
- Access control

## 🐛 Error Handling

All endpoints return structured error responses:

```json
{
  "detail": "Error message here",
  "status_code": 500
}
```

Common status codes:
- `200`: Success
- `404`: Resource not found
- `500`: Server error
- `503`: Service unavailable (LSP server not running)

## 📈 Performance

- **Caching**: Symbol cache built on startup
- **Async**: FastAPI provides async request handling
- **Limits**: Most search endpoints support result limiting
- **Pagination**: Can be added for large result sets

## 🔧 Development

### Adding New Endpoints
1. Add endpoint function to `lsp_api.py`
2. Define Pydantic models for request/response
3. Add error handling
4. Update documentation

### Custom Configuration
Modify `.pylsp.json` to customize LSP behavior:
```json
{
  "plugins": {
    "flake8": {"maxLineLength": 120},
    "rope_completion": {"enabled": true},
    "jedi_completion": {"fuzzy": true}
  }
}
```

---

**🎉 Complete REST API with Swagger documentation for all LSP functionality!**

Access the interactive Swagger documentation at: `http://localhost:8000/docs`