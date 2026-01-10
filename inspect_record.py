import requests
import os
from dotenv import load_dotenv
import json

load_dotenv()
api_key = os.getenv("DATAGOVINDIA_API_KEY")

def inspect_record():
    url = "https://api.data.gov.in/lists"
    params = {
        "api-key": api_key,
        "format": "json",
        "limit": 1,
        "filters[title]": "pollution"
    }
    
    resp = requests.get(url, params=params)
    if resp.status_code == 200:
        data = resp.json()
        if data.get("records"):
            print(json.dumps(data["records"][0], indent=2))
    else:
        print(resp.text)

if __name__ == "__main__":
    inspect_record()
