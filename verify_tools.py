import os
import sys
import json
from dotenv import load_dotenv

# Ensure we can import from main
sys.path.append(os.getcwd())
load_dotenv()

from main import search_datasets, get_resource_data

def verify():
    print("Beginning Verification Suite...")

    # 1. Search
    print("\n[1] Testing search_datasets('pollution')...")
    search_res = search_datasets("pollution")
    print(f"Result Type: {type(search_res)}")
    print(f"Result Preview: {search_res[:200]}...")

    if "Error" in search_res:
        print(f"FAIL: {search_res}")
        return

    # Attempt to extract a resource ID from the JSON response
    resource_id = None
    try:
        data = json.loads(search_res)
        if isinstance(data, list) and len(data) > 0:
            resource_id = data[0].get("id")
            print(f"\nExtracted Resource ID: {resource_id}")
    except Exception:
        print("Could not parse search result JSON")

    if resource_id:
        print(f"\n[2] Testing get_resource_data('{resource_id}')...")
        data_res = get_resource_data(resource_id, limit=2)
        print("Data result preview:", str(data_res)[:500])

        # Verify cleaning
        if "Error" not in data_res:
            print("\n[PASS] get_resource_data succeeded.")
        else:
            print(f"\n[WARN] get_resource_data returned: {data_res}")

    print("\n[3] Testing get_resource_data with invalid ID...")
    print(get_resource_data("invalid-uuid-123"))

if __name__ == "__main__":
    verify()
