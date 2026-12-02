"""HTTP wrapper for the mcp-archimate stdio server.

The PyPI package builds ONE shared FastMCP instance (`mcp`) with all 45
tools/prompts/resources registered on it; its own main() only runs stdio.
We import that same instance and run it over streamable HTTP instead.

Binding is controlled by env vars (FastMCP settings read FASTMCP_*):
    FASTMCP_HOST  (default 127.0.0.1)
    FASTMCP_PORT  (default 8000)
Endpoint path defaults to /mcp.
"""

import os

from pyarchimate_mcp_server.server import mcp


def main() -> None:
    # Set explicitly instead of relying on FASTMCP_* env parsing.
    # 8001 so it never collides with the FastAPI app planned on 8000.
    mcp.settings.host = os.environ.get("FASTMCP_HOST", "127.0.0.1")
    mcp.settings.port = int(os.environ.get("FASTMCP_PORT", "8001"))
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
