import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    # StdioServerParameters = "spawn this command, talk to it over stdin/stdout"
    params = StdioServerParameters(command="uv", args=["run", "mcp-archimate"])
    async with stdio_client(params) as (read, write):   # spawns the server
        async with ClientSession(read, write) as session:
            await session.initialize()                    # the handshake
            tools = await session.list_tools()            # exactly what the button did
            for t in tools.tools:
                desc = (t.description or "").splitlines()[0]
                print(f"{t.name:35s} {desc}")

asyncio.run(main())