import asyncio
from fastmcp import Client
from pathlib import Path

# SERVER_FILE = "../mcp_servers/utilityServer.py"
SERVER_FILE = "../mcp_servers/weatherServer.py"

async def main():
    async with Client(Path(SERVER_FILE)) as client:
        tools = await client.list_tools()
        print(f"{SERVER_FILE} has {len(tools)} tool(s)\n")

        for tool in tools:
            print("Tool Name:", tool.name)
            print("Description:", tool.description)
            print("Input:", tool.input_schema)
            print()

        result = await client.call_tool(tool.name, {"city": "Indore"})
        print("Result     :", result.content[0].text)

asyncio.run(main())