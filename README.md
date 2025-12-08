# datagovindia-mcp

MCP Server for India's Open Government Data platform (**236,510+ datasets**).

[![PyPI](https://img.shields.io/pypi/v/datagovindia-mcp)](https://pypi.org/project/datagovindia-mcp/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## Installation

```bash
pip install datagovindia-mcp
```

Or from source:

```bash
git clone https://github.com/your-username/datagovindia-mcp
cd datagovindia-mcp
pip install -e .
```

## Configuration

Get your API key from [data.gov.in](https://data.gov.in) and set it:

```bash
export DATAGOVINDIA_API_KEY=your_key_here
```

Or create a `.env` file:

```
DATAGOVINDIA_API_KEY=your_key_here
```

## Usage

### 1. Local (stdio mode)

```bash
datagovindia-mcp
```

### 2. HTTP Server (for team access)

```bash
datagovindia-mcp --transport sse --port 8000
```

Connect via: `http://localhost:8000/sse`

### 3. Docker

```bash
docker-compose up datagovindia-mcp-http
```

## MCP Client Configuration

### Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "datagovindia": {
      "command": "datagovindia-mcp"
    }
  }
}
```

### VS Code / Cline

Add to settings:

```json
{
  "mcp.servers": {
    "datagovindia": {
      "command": "datagovindia-mcp",
      "env": {"DATAGOVINDIA_API_KEY": "your_key"}
    }
  }
}
```

## Tools

| Tool | Description |
|------|-------------|
| `get_status()` | Health check |
| `list_datasets(limit, offset, sector)` | Browse datasets |
| `search_datasets(query, limit)` | Search by title |
| `get_resource_data(resource_id, limit, offset)` | Fetch data |
| `get_resource_info(resource_id)` | Resource metadata |

## License

MIT
