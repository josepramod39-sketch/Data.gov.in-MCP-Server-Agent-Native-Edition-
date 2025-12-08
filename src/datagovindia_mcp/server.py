"""
Data.gov.in MCP Server

An MCP server providing access to India's Open Government Data platform (236,510+ datasets).
Supports stdio, SSE, and streamable-http transports for flexible deployment.
"""

from fastmcp import FastMCP
import os
import sys
import requests
import pandas as pd
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from typing import Optional
from urllib.parse import urlencode

# Load environment variables
load_dotenv()

# Constants
API_BASE_URL = "https://api.data.gov.in"
DEFAULT_TIMEOUT = 30
MAX_RETRIES = 3

# Initialize FastMCP server
mcp = FastMCP("DataGovIndia")

# Get API key
api_key = os.getenv("DATAGOVINDIA_API_KEY")

# Optional: Initialize datagovindia for advanced features
datagov = None
try:
    from datagovindia import DataGovIndia
    if api_key:
        datagov = DataGovIndia(api_key=api_key)
except ImportError:
    pass


# ============================================================================
# Helper Functions
# ============================================================================

@retry(
    stop=stop_after_attempt(MAX_RETRIES),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type((requests.exceptions.Timeout, requests.exceptions.ConnectionError))
)
def _make_api_request(endpoint: str, params: dict, timeout: int = DEFAULT_TIMEOUT) -> dict:
    """Make a request to the data.gov.in API with retry logic."""
    params["api-key"] = api_key
    params["format"] = "json"
    
    url = f"{API_BASE_URL}/{endpoint}"
    response = requests.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    return response.json()


def _format_records_as_markdown(records: list, columns: Optional[list] = None) -> str:
    """Convert a list of records to a Markdown table."""
    if not records:
        return "No records found."
    
    df = pd.DataFrame(records)
    
    if columns:
        df = df[[c for c in columns if c in df.columns]]
    else:
        preferred = ['title', 'org', 'sector', 'source', 'created', 'updated', 'index_name']
        available = [c for c in preferred if c in df.columns]
        if available:
            df = df[available]
    
    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = df[col].astype(str).str[:80]
    
    return df.to_markdown(index=False)


def _check_api_key() -> Optional[str]:
    """Check if API key is configured."""
    if not api_key:
        return "Error: DATAGOVINDIA_API_KEY not set. Please configure your environment."
    return None


# ============================================================================
# MCP Tools
# ============================================================================

@mcp.tool()
def get_status() -> str:
    """Get the current status of the MCP server."""
    status = []
    
    if api_key:
        status.append(f"✓ API Key configured: {api_key[:8]}...{api_key[-4:]}")
    else:
        status.append("✗ API Key NOT configured")
    
    if datagov:
        status.append("✓ datagovindia library loaded")
    else:
        status.append("○ datagovindia library not available (optional)")
    
    try:
        result = _make_api_request("lists", {"limit": 1}, timeout=10)
        total = result.get("total", "unknown")
        status.append(f"✓ API connectivity OK. Total resources: {total}")
    except Exception as e:
        status.append(f"✗ API connectivity FAILED: {str(e)[:100]}")
    
    return "\n".join(status)


@mcp.tool()
def list_datasets(limit: int = 10, offset: int = 0, sector: str = "") -> str:
    """
    List available datasets from data.gov.in.
    
    Args:
        limit: Number of results (max 100)
        offset: Records to skip for pagination
        sector: Optional filter (e.g., "Health", "Education")
    """
    error = _check_api_key()
    if error:
        return error
    
    limit = min(limit, 100)
    
    params = {
        "limit": limit,
        "offset": offset,
        "filters[active]": 1,
        "sort[updated]": "desc"
    }
    
    if sector:
        params["filters[sector]"] = sector
    
    try:
        result = _make_api_request("lists", params)
        records = result.get("records", [])
        total = result.get("total", 0)
        
        if not records:
            return "No datasets found."
        
        output = f"**Showing {len(records)} of {total} total datasets**\n\n"
        output += _format_records_as_markdown(records)
        
        if offset + len(records) < total:
            output += f"\n\n*Use offset={offset + limit} to see more.*"
        
        return output
        
    except requests.exceptions.HTTPError as e:
        return f"API Error: {e.response.status_code} - {e.response.text[:200]}"
    except Exception as e:
        return f"Error: {str(e)}"


@mcp.tool()
def search_datasets(query: str, limit: int = 10) -> str:
    """
    Search for datasets by title.
    
    Args:
        query: Search term
        limit: Maximum results (max 50)
    """
    error = _check_api_key()
    if error:
        return error
    
    limit = min(limit, 50)
    
    params = {
        "limit": limit,
        "filters[active]": 1,
        "filters[title]": query,
        "sort[updated]": "desc"
    }
    
    try:
        result = _make_api_request("lists", params)
        records = result.get("records", [])
        total = result.get("total", 0)
        
        if not records:
            return f"No datasets found matching '{query}'."
        
        output = f"**Found {total} datasets matching '{query}'**\n\n"
        output += _format_records_as_markdown(records)
        
        return output
        
    except Exception as e:
        return f"Error: {str(e)}"


@mcp.tool()
def get_resource_data(resource_id: str, limit: int = 100, offset: int = 0) -> str:
    """
    Fetch data from a specific resource.
    
    Args:
        resource_id: The resource index_name
        limit: Rows to return (max 500)
        offset: Rows to skip for pagination
    """
    error = _check_api_key()
    if error:
        return error
    
    limit = min(limit, 500)
    
    params = {"limit": limit, "offset": offset}
    
    try:
        result = _make_api_request(f"resource/{resource_id}", params)
        records = result.get("records", [])
        total = result.get("total", 0)
        
        if not records:
            return f"No data found for '{resource_id}'."
        
        output = f"**Resource: {resource_id}**\n"
        output += f"Rows {offset + 1}-{offset + len(records)} of {total}\n\n"
        
        df = pd.DataFrame(records)
        for col in df.columns:
            if df[col].dtype == 'object':
                df[col] = df[col].astype(str).str[:50]
        
        output += df.to_markdown(index=False)
        
        if offset + len(records) < total:
            output += f"\n\n*Use offset={offset + limit} for more.*"
        
        return output
        
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            return f"Resource '{resource_id}' not found."
        return f"API Error: {e.response.status_code}"
    except Exception as e:
        return f"Error: {str(e)}"


@mcp.tool()
def get_resource_info(resource_id: str) -> str:
    """Get metadata for a specific resource."""
    error = _check_api_key()
    if error:
        return error
    
    params = {"filters[index_name]": resource_id, "limit": 1}
    
    try:
        result = _make_api_request("lists", params)
        records = result.get("records", [])
        
        if not records:
            return f"Resource '{resource_id}' not found."
        
        info = records[0]
        
        output_lines = [f"# {info.get('title', 'Unknown')}"]
        output_lines.append("")
        
        fields = [
            ("Index Name", "index_name"),
            ("Organization", "org"),
            ("Sector", "sector"),
            ("Source", "source"),
            ("Created", "created"),
            ("Updated", "updated"),
        ]
        
        for label, key in fields:
            if key in info and info[key]:
                output_lines.append(f"**{label}:** {str(info[key])[:200]}")
        
        return "\n".join(output_lines)
        
    except Exception as e:
        return f"Error: {str(e)}"


# ============================================================================
# Entry Points
# ============================================================================

def main():
    """CLI entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Data.gov.in MCP Server")
    parser.add_argument("--transport", choices=["stdio", "sse", "streamable-http"], 
                        default="stdio", help="Transport mode")
    parser.add_argument("--host", default="0.0.0.0", help="Host for HTTP modes")
    parser.add_argument("--port", type=int, default=8000, help="Port for HTTP modes")
    
    args = parser.parse_args()
    
    if not api_key:
        print("WARNING: DATAGOVINDIA_API_KEY not set.", file=sys.stderr)
    
    if args.transport == "stdio":
        mcp.run()
    elif args.transport == "sse":
        mcp.run(transport="sse", host=args.host, port=args.port)
    elif args.transport == "streamable-http":
        mcp.run(transport="streamable-http", host=args.host, port=args.port)


if __name__ == "__main__":
    main()
