import requests
import os
from dotenv import load_dotenv
import json

load_dotenv()
api_key = os.getenv("DATAGOVINDIA_API_KEY")

def test_resource():
    # ID from previous step
    resource_id = "m6tq46riezp08lb2rvkce1pm8wrzvq7s" 
    url = f"https://api.data.gov.in/resource/{resource_id}"
    params = {
        "api-key": api_key,
        "format": "json",
        "limit": 5
    }
    
    print(f"Requesting {url}...")
    try:
        resp = requests.get(url, params=params)
        print(f"Status Code: {resp.status_code}")
        
        if resp.status_code == 200:
            data = resp.json()
            print("Response Preview:")
            print(json.dumps(data, indent=2)[:1000])
        else:
            print(f"Error: {resp.text}")
            
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    test_resource()
