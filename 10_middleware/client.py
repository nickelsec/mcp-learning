import asyncio

from fastmcp import Client

# Middleware is entirely Server side -> there is nothing to configure on the
# client. This client just calls tools, watch the Server's logs to see the
# middleware fire around each call


def header(title: str) -> None:
    """Print a section divider."""
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


async def main() -> None:
    """Call each tool to trigger the different middleware behaviours."""
    client: Client = Client("http://127.0.0.1:8000/mcp")

    async with client:
        # Normal call -> logging + timing wrap it 
        header("add(2, 3)  -> logging + timing")
        result = await client.call_tool("add", {"a": 2, "b": 3})
        print(f"  -> {result.data}")

        # Slow call -> timing shows a real duration 
        header("slow_square(9)  -> timing shows measurable ms")
        result = await client.call_tool("slow_square", {"n": 9})
        print(f"  -> {result.data}")

        # Blocked call -> middleware short circuits 
        # The BlocklistMiddleware raises Before the handler runs, so this
        # call fails. We catch the error to prove the tool never executed
        header("dangerous_tool()  -> blocked by middleware")
        try:
            result = await client.call_tool("dangerous_tool", {})
            print(f"  -> {result.data}   (!! should not happen)")
        except Exception as e:
            print(f"  -> refused as expected: {e}")


if __name__ == "__main__":
    asyncio.run(main())