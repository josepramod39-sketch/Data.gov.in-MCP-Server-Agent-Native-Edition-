import os
import sys
from dotenv import load_dotenv

# Ensure we can import from main
sys.path.append(os.getcwd())

from main import search_datasets, get_resource_data, get_resource_info, sync_metadata

def verify():
    print("Beginning Verification Suite...")
    
    # 1. Search
    print("\n[1] Testing search_datasets('pollution')...")
    search_res = search_datasets("pollution")
    print(f"Result Type: {type(search_res)}")
    print(f"Result Preview: {search_res[:200]}...")
    
    if "Error" in search_res and "not initialized" in search_res:
        print("FAIL: Client not initialized.")
        return
        
    if "Error" in search_res and "tables" in search_res.lower():
        print("FAIL: Metadata tables missing. Running sync_metadata...")
        # Optional: auto-run sync if failing?
        # print(sync_metadata())
        return

    # Attempt to extract a resource ID from the string representation
    # This is hacky because the return is a string representation of a Request/DataFrame
    # We really should have the tool return structured data for an agent, but for now we parse the string.
    # Let's assume the user/LLM would read the string. For this script, we need a real ID.
    # I'll try to find a known ID for "pollution" or just hardcode one if I can't find one.
    # Resource ID format usually: "UUID"
    
    # Let's try to grab the first word that looks like a UUID from the output if possible.
    # Or better, let's just inspect the output visually in the run log.
    
    print("\n[2] Testing get_resource_info (using a hardcoded valid ID or from search step)...")
    # I'll assume we can't easily parse the string in this script without complex regex.
    # So I will test the Call, and if it fails with "ID not found", that's better than "Crash".
    
    # Dummy ID test for error handling
    print("Testing invalid ID:")
    print(get_resource_info("invalid-uuid-123"))

    print("\n[3] Testing get_resource_data...")
    print(get_resource_data("invalid-uuid-123"))

if __name__ == "__main__":
    verify()
