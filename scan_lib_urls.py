import datagovindia
import os
import re

path = os.path.dirname(datagovindia.__file__)

url_pattern = re.compile(r'https?://[^\s"\']+')

for root, dirs, files in os.walk(path):
    for file in files:
        if file.endswith(".py"):
            full_path = os.path.join(root, file)
            try:
                with open(full_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    matches = url_pattern.findall(content)
                    if matches:
                        print(f"\n--- {file} ---")
                        for match in matches:
                            print(match)
            except Exception as e:
                print(f"Could not read {file}: {e}")
