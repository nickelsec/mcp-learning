import asyncio
from pathlib import Path

from fastmcp import Client


async def main():
    # Connect to the MCP server
    client = Client(Path(__file__).parent / "server.py")

    async with client:
        # Discover available tools
        tools = await client.list_tools()
        print("Available tools:")
        for tool in tools:
            print(f"- {tool.name}")

        # Call the add tool
        result = await client.call_tool(
            "add",
            {"a": 3, "b": 4},
        )
        print("\n-------add-------")
        print(result.data)

        # Call the greet tool
        result = await client.call_tool(
            "greet",
            {"name": "Nickel"},
        )
        print("\n-------greet-------")
        print(result.data)

        # Call the logo tool
        result = await client.call_tool("logo")
        print("\n-------logo-------")
        for item in result.content:
            print(type(item).__name__)


if __name__ == "__main__":
    asyncio.run(main())