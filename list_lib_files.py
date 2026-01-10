import datagovindia
import os

path = os.path.dirname(datagovindia.__file__)
print(f"Listing files in {path}:")
for root, dirs, files in os.walk(path):
    for file in files:
        print(os.path.join(root, file))
