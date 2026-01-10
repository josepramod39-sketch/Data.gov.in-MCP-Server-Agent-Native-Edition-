from fastmcp import FastMCP
import requests
import os
import json
import re
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize FastMCP server
mcp = FastMCP("DataGovIndia")

API_KEY = os.getenv("DATAGOVINDIA_API_KEY")

def clean_key(key: str) -> str:
    """
    Clean and normalize a key string.
    e.g., "State Name" -> "state_name", "Total (2011)" -> "total_2011"
    """
    # Lowercase
    k = key.lower()
    # Replace non-alphanumeric (excluding underscore) with underscore
    k = re.sub(r'[^a-z0-9_]', '_', k)
    # Collapse multiple underscores
    k = re.sub(r'_+', '_', k)
    # Strip leading/trailing underscores
    return k.strip('_')

@mcp.tool()
def search_datasets(query: str) -> str:
    """
    Search for datasets on data.gov.in. 
    Returns a list of matching resources with their IDs, Titles, Descriptions, and Recency.
    
    Args:
        query: The search term (e.g., "pollution", "literacy").
    """
    if not API_KEY:
        return "Error: DATAGOVINDIA_API_KEY not set."
        
    url = "https://api.data.gov.in/lists"
    
    # Strategy 1: Title Filter (High Precision)
    params = {
        "api-key": API_KEY,
        "format": "json",
        "limit": 10,
        "filters[title]": query
    }
    
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        records = data.get("records", [])
        
        # Strategy 2: Global Search Fallback (High Recall)
        if not records:
            print(f"No results for title match '{query}', trying global search...")
            # Remove filter, add 'q' param
            params.pop("filters[title]")
            params["q"] = query
            
            resp = requests.get(url, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            records = data.get("records", [])

        if not records:
            return f"No datasets found for '{query}'."
            
        # Format results for the LLM
        # We want to give it enough info to pick a resource.
        formatted = []
        for r in records:
            item = {
                "id": r.get("index_name"),
                "title": r.get("title"),
                "description": r.get("desc"),
                "last_updated": r.get("updated_date"), # Level 2 Optimization: Recency
                "organization": r.get("org_type"),     # Level 2 Optimization: Context
                "source": r.get("source")
            }
            formatted.append(item)
            
        return json.dumps(formatted, indent=2)
        
    except Exception as e:
        return f"Error searching datasets: {str(e)}"

@mcp.tool()
def get_resource_data(resource_id: str, limit: int = 20) -> str:
    """
    Fetch and clean data from a specific resource.
    
    Args:
        resource_id: The ID of the resource (found via search_datasets).
        limit: Number of records to fetch (max 100 recommended for context window).
    """
    if not API_KEY:
        return "Error: DATAGOVINDIA_API_KEY not set."
        
    url = f"https://api.data.gov.in/resource/{resource_id}"
    params = {
        "api-key": API_KEY,
        "format": "json",
        "limit": limit
    }
    
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        
        records = data.get("records", [])
        if not records:
            return "No data records found in this resource."
            
        # Clean the data
        cleaned_records = []
        for r in records:
            clean_r = {clean_key(k): v for k, v in r.items()}
            cleaned_records.append(clean_r)
            
        return json.dumps(cleaned_records, indent=2)
        
    except Exception as e:
        return f"Error fetching resource data: {str(e)}"

if __name__ == "__main__":
    mcp.run()
