import sys
import os
import json
# Simulate mcp tool call by importing functions, 
# but fastmcp wraps them. We'll import them. 
# fastmcp decorator returns an object that might be callable or not depending on version.
# If not callable, we test the logic via a new script that just copies the logic 
# OR we rely on the logic being identical to what we just wrote. 
# Better: FastMCP tools ARE callable in recent versions or via .run().
# Let's try importing and calling. If it fails (like before), we'll do a mock test.

try:
    from main import search_datasets, get_resource_data
except ImportError:
    print("Could not import main.")
    sys.exit(1)

def test():
    print("--- Testing search_datasets('pollution') ---")
    res = search_datasets("pollution")
    print("Result type:", type(res))
    print("Result preview:", str(res)[:500])
    
    # Try to extract an ID from the JSON string
    resource_id = None
    try:
        data = json.loads(res)
        if isinstance(data, list) and len(data) > 0:
            resource_id = data[0].get("id")
            print(f"\nExtracted Resource ID: {resource_id}")
    except:
        print("Could not parse search result JSON")
        
    if resource_id:
        print(f"\n--- Testing get_resource_data('{resource_id}') ---")
        data_res = get_resource_data(resource_id, limit=2)
        print("Data result preview:", str(data_res)[:500])
        
        # Verify cleaning
        if "state_name" in data_res.lower() or "city" in data_res.lower():
             print("\n[PASS] Data appears to be cleaned (keys are clean strings).")
        else:
             print("\n[WARN] Check data keys for cleaning.")

if __name__ == "__main__":
    test()
