import requests
import os
from dotenv import load_dotenv
import json

load_dotenv()
api_key = os.getenv("DATAGOVINDIA_API_KEY")

def test_search_params():
    url = "https://api.data.gov.in/lists"
    base_params = {
        "api-key": api_key,
        "format": "json",
        "limit": 5
    }
    
    # List of params to try
    trials = [
        {"filters[title]": "pollution"},
        {"q": "pollution"},
        {"query": "pollution"},
        {"title": "pollution"} # Sometimes simple key-value works
    ]
    
    for trial in trials:
        print(f"\n--- Testing params: {trial} ---")
        params = {**base_params, **trial}
        try:
            resp = requests.get(url, params=params)
            if resp.status_code == 200:
                data = resp.json()
                total = data.get("total", "Unknown")
                print(f"Total Records Found: {total}")
                if data.get("records"):
                    print(f"First Record Title: {data['records'][0].get('title')}")
            else:
                print(f"Error {resp.status_code}: {resp.text}")
        except Exception as e:
            print(f"Exception: {e}")

if __name__ == "__main__":
    test_search_params()
