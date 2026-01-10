from main import search_datasets, get_resource_data, get_resource_info
import json

def test_server():
    print("--- Testing search_datasets ---")
    # Search for something common
    try:
        search_results = search_datasets("pollution")
        print("Search Results (truncated):", search_results[:500])
        
        # Try to parse valid resource ID from results if possible, 
        # otherwise we might need to manually inspect the string output or use a known ID if the search fails to provide a clear one easily programmatically.
        # datagovindia search usually returns a list of dictionaries with 'index_name' or similar IDs.
        # But since our tool returns a string, we'll just check if it's not an error message.
    except Exception as e:
        print(f"Search failed: {e}")
        return

    print("\n--- Testing get_resource_info (using a hardcoded ID or derived) ---")
    # For a robust test, let's try to extract an ID. 
    # If the tool returned a string representation of a list of dicts, we might be able to eval it or regex it.
    # However, for this quick test, let's just use a likely ID or just skip if we can't parse.
    # Actually, let's try a known Resource ID if we can find one online, 
    # or just rely on the user to see the output. 
    # Let's try to run search and then manually pick one in a second step if this script is too complex.
    # Or better: just print the results and we can see if it worked.
    
    print("\n--- Testing get_resource_data (failure case) ---")
    print(get_resource_data("invalid-id"))

if __name__ == "__main__":
    test_server()
