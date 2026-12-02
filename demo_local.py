"""Fully-local MCP usage demo: drive the mcp-archimate stdio server from Python.

No HTTP, no ports. We spawn `uv run mcp-archimate` as a child process and
speak JSON-RPC to it over stdin/stdout — the same thing an MCP client
(Inspector, VS Code, Vibe) does.

Paths are configurable via env vars (defaults are relative to this file):
    DEMO_OUT        output .archimate file   (default: ./demo.archimate)
"""

import asyncio
import json
import os
import re
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).parent.resolve()
OUT = Path(os.environ.get("DEMO_OUT", HERE / "demo.archimate")).resolve()

# The server sandboxes disk access: read/write only inside these roots
# (semicolon-separated on Windows). Default: the folder of the output file
# plus an exports/ sibling.
ENV = {
    **os.environ,
    "MCP_ARCHIMATE_ALLOWED_READ_ROOTS": os.environ.get(
        "MCP_ARCHIMATE_ALLOWED_READ_ROOTS", str(OUT.parent)),
    "MCP_ARCHIMATE_ALLOWED_WRITE_ROOTS": os.environ.get(
        "MCP_ARCHIMATE_ALLOWED_WRITE_ROOTS",
        f"{OUT.parent};{OUT.parent / 'exports'}"),
}


def tool_text(result) -> str:
    """Tool results arrive as a list of content blocks; grab the text of the first."""
    return result.content[0].text


def extract_id(text: str) -> str:
    """The server returns JSON text; pull the first "id" value out of it."""
    m = re.search(r'"id"\s*:\s*"([^"]+)"', text)
    if not m:
        raise RuntimeError(f"no id in response: {text[:300]}")
    return m.group(1)


async def main() -> None:
    params = StdioServerParameters(command="uv", args=["run", "mcp-archimate"], env=ENV)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 1. Start a fresh in-memory model ("active model" from now on)
            r = await session.call_tool("create_empty_model", {"name": "Demo Model"})
            print("create_empty_model ->", tool_text(r)[:120])

            # 2. Add two elements; the server assigns IDs we need later
            r = await session.call_tool("add_element", {
                "element_type": "BusinessActor", "name": "Customer",
                "description": "A person who places orders"})
            actor_id = extract_id(tool_text(r))
            print(f"add_element Customer -> id={actor_id}")

            r = await session.call_tool("add_element", {
                "element_type": "BusinessService", "name": "Order Service",
                "description": "Exposed service for placing orders"})
            service_id = extract_id(tool_text(r))
            print(f"add_element Order Service -> id={service_id}")

            # 3. Connect them: the service Serves the actor
            r = await session.call_tool("add_relationship", {
                "relationship_type": "Serving",
                "source_id": service_id, "target_id": actor_id,
                "name": "serves"})
            print("add_relationship ->", tool_text(r)[:120])

            # 4. Ask the server what the model looks like now (state check)
            r = await session.call_tool("summarize_model", {})
            print("summarize_model ->", tool_text(r)[:400])

            # 5. Persist: write real .archimate XML (openable in Archi) to disk
            r = await session.call_tool("export_model_to_file", {"path": str(OUT)})
            print("export_model_to_file ->", tool_text(r)[:200])

    print(f"\nDone. Open {OUT} in Archi to see the model.")


asyncio.run(main())
