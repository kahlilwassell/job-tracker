"""Write the OpenAPI schema without starting a server.

Usage: python -m app.export_openapi out.json
"""

import json
import sys

from app.main import app

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "openapi.json"
    with open(out, "w") as f:
        json.dump(app.openapi(), f, indent=2, sort_keys=True)
        f.write("\n")
