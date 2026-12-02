# archimate-mcp-wrapper

Run the [`mcp-archimate`](https://github.com/byrondelgado/mcp-archimate)
stdio MCP server (45 tools for building ArchiMate models: elements,
relationships, views, validation, SVG rendering, …) over **streamable HTTP**
instead of stdio, so browser/IDE/remote clients can connect by URL.

The wrapper itself is deliberately thin: the PyPI package builds one shared
FastMCP instance with all tools registered; this package just imports that
instance and runs it with a different transport.

> Attribution: all ArchiMate tooling comes from byrondelgado's
> `mcp-archimate` (PyPI). This repo only changes the transport and adds demo
> scripts.

## Quickstart

```powershell
uv sync
uv run archimate-mcp          # serves http://127.0.0.1:8001/mcp
```

Binding is controlled by env vars: `FASTMCP_HOST` (default `127.0.0.1`),
`FASTMCP_PORT` (default `8001`, chosen so it never collides with a FastAPI
app on 8000).

## Verify

- MCP Inspector: `npx @modelcontextprotocol/inspector uv run mcp-archimate`
  (stdio) or point it at `http://127.0.0.1:8001/mcp`
- curl smoke test:
  `curl -X POST http://127.0.0.1:8001/mcp -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"curl","version":"0"}}}'`
- List the 45 tools without a server: `uv run list_tools.py`

## Local demo (no HTTP)

`uv run demo_local.py` spawns the stdio server as a child process, speaks
JSON-RPC to it, builds a tiny model (Customer ←served by— Order Service)
and writes `demo.archimate` (openable in [Archi](https://www.archimatetool.com)).
The server sandboxes disk access via env vars; the demo sets
`MCP_ARCHIMATE_ALLOWED_READ_ROOTS` / `..._WRITE_ROOTS` to the output folder.

## Connect from an editor/agent

- **VS Code**: `.vscode/mcp.json` → `{"servers": {"archimate": {"type": "http",
  "url": "http://127.0.0.1:8001/mcp"}}}` (or stdio with the `mcp-archimate`
  command), then use the tools in Copilot agent mode.
- **Vibe**: `vibe mcp add archimate --transport streamable-http --url http://127.0.0.1:8001/mcp`
  (stdio variant: `--transport stdio --command <venv>\Scripts\mcp-archimate.exe`
  plus the two `MCP_ARCHIMATE_ALLOWED_*_ROOTS` env vars).

## Files

- `src/archimate_mcp/__init__.py` — the HTTP wrapper (`main()`)
- `demo_local.py` — end-to-end stdio demo (build model → export .archimate)
- `list_tools.py` — dump all tool names/descriptions

## Next steps

- Dockerfile + compose (API on 8000, MCP on 8001, volume mounts to `data\`)
- `0.0.0.0` binding only behind a reverse proxy with auth — the server has none
