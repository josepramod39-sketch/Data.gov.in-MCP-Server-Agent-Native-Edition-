from datagovindia import DataGovIndia
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("DATAGOVINDIA_API_KEY")

try:
    dg = DataGovIndia(api_key=api_key)
    print("Client initialized.")
    
    print("\n--- Testing search ---")
    results = dg.search("pollution")
    print(f"Search results type: {type(results)}")
    
    # Check if empty or error
    results_str = str(results)
    if "Error" in results_str and "tables" in results_str.lower():
        print("FAIL: Metadata still needs syncing.")
    else:
        print("Search seems successful (or at least no table error).")
        print(results_str[:400])
        
    # Assuming results is a list of dicts from the library
    if isinstance(results, list) and len(results) > 0:
        res_id = results[0].get('index_name')
        if res_id:
            print(f"\n--- Testing get_resource_data for ID: {res_id} ---")
            data = dg.get_data(res_id)
            print(str(data)[:400])
            
            print(f"\n--- Testing get_resource_info for ID: {res_id} ---")
            info = dg.get_resource_info(res_id)
            print(str(info)[:400])
    
except Exception as e:
    print(f"Error occurred: {e}")
