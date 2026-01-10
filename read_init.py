import datagovindia
import os

path = os.path.dirname(datagovindia.__file__)
config_path = os.path.join(path, "__init__.py")

with open(config_path, "r", encoding="utf-8") as f:
    print(f.read())
