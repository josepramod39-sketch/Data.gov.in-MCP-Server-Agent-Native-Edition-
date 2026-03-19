from main import search_datasets, get_resource_data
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

    print("\n--- Testing get_resource_data (failure case) ---")
    print(get_resource_data("invalid-id"))

if __name__ == "__main__":
    test_server()
