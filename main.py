"""
Backwards compatibility - runs the server from the old main.py location.
For new installations, use: datagovindia-mcp
"""
from src.datagovindia_mcp.server import main

if __name__ == "__main__":
    main()
