import asyncio
from fastmcp import Client
from pathlib import Path

# SERVER_FILE = "../mcp_servers/utilityServer.py"
# SERVER_FILE = "../mcp_servers/weatherServer.py"
SERVER_FILE = '../mcp_servers/knowledgeBase/knowledgeBaseSerever.py'

async def main():
    async with Client(Path(SERVER_FILE)) as client:
        tools = await client.list_tools()
        print(f"{SERVER_FILE} has {len(tools)} tool(s)\n")

        for tool in tools:
            print("Tool Name:", tool.name)
            print("Description:", tool.description)
            print("Input:", tool.input_schema)
            print()

        #result = await client.call_tool(tool.name, {"city": "Indore"})
        result = await client.call_tool(tool.name, {"user_query" : "What is the comapany's policy on medical leave?"})
        print("Result     :", result.content[0].text)

asyncio.run(main())