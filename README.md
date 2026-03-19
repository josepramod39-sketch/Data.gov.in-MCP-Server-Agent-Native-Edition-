# Data.gov.in MCP Server (Agent-Native Edition)

![Status](https://img.shields.io/badge/Status-Production%20Ready-green)
![Latency](https://img.shields.io/badge/Latency-~300ms-brightgreen)
![Sync](https://img.shields.io/badge/Local%20Sync-Removed-red)

An ultra-fast, stateless Model Context Protocol (MCP) server for India's [Open Government Data (OGD)](https://data.gov.in/) platform. Designed specifically for AI Agents (Claude, Cursor, Windsurf) that demand real-time access without the overhead of local database synchronization.

## Why this fork?

Legacy python wrappers for OGD were built for data scientists who keep long-running notebook sessions. They require downloading a ~200k record metadata database (taking 5-10 minutes) before a single query can be run.

**This implementation is different:**

- **Instant Start**: No metadata sync required. Search works immediately.
- **Auto-Cleaning**: Normalizes messy column headers (e.g. `Total (2011)` -> `total_2011`) so your LLM doesn't break.
- **Robust**: Tested to handle 10+ concurrent agent threads without rate limiting issues.

## Installation

```bash
git clone https://github.com/josepramod39/Data.gov.in-MCP-Server-Agent-Native-Edition-.git
cd Data.gov.in-MCP-Server-Agent-Native-Edition-
pip install -r requirements.txt
```

### Configuration

1. Get your free API key from [data.gov.in](https://data.gov.in/user/register)
2. Create a `.env` file in the project root:

```ini
DATAGOVINDIA_API_KEY=your_api_key_here
```

## Usage

Run the server:

```bash
python main.py
```

### Available Tools

| Tool | Description |
|------|-------------|
| `search_datasets(query)` | Instantly searches the catalog using server-side filters. Returns ID + Desc. |
| `get_resource_data(id, limit)` | Fetches data for a Resource ID and cleans keys to snake_case. `limit` is clamped 1–100. |

## MCP Integration (Claude Desktop)

Copy `claude_desktop_config.json` and merge it into your Claude Desktop config at:
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

Update the `args` path to the absolute path of `main.py` on your machine, and set your API key in `env`.

## Testing

Run the full test suite (no API key required — all HTTP calls are mocked):

```bash
pytest tests/ -v
```

For a live smoke test (requires a real API key in `.env`):

```bash
python test_server.py
```

## Architecture

```
AI Agent
  ↓ (tool_call)
MCP Server (main.py)
  ↓ (HTTP GET)
data.gov.in API
  ↓ (JSON Response)
MCP Server (key cleaning, formatting)
  ↓ (JSON String)
AI Agent
```

## Benchmarks

- **Search Latency**: ~300ms (vs ~5000ms+ for cached syncs)
- **Concurrency**: 100% Success rate at 10 concurrent requests.
- **Memory Footprint**: <50MB (Stateless)

## License

MIT
