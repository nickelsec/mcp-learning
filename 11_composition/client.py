from fastmcp import Client
import asyncio
from pathlib import Path


# Composition is entirely a Server concern
# From out here the composed server looks like one server whose tools are
# prefixed by their source sub server:
# - math_add, math_multiply, text_shout, text_reverse, utils_ping
# The client can't tell (and doesn't care) that these came from three
# separate sub servers -> that's the point of composition


def header(title: str) -> None:
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


async def main() -> None:
    client = Client(Path(__file__).parent / "server.py")

    async with client:
        # the composed surface —> all sub servers tools, prefixed, one flat list
        header("tools/list")
        tools = await client.list_tools()
        for t in tools:
            print(f"  - {t.name}")

        # from the math sub server (mount)
        header("math_multiply(4, 5)")
        result = await client.call_tool("math_multiply", {"a": 4, "b": 5})
        print(f"  -> {result.data}")

        # from the text sub server (mount)
        header("text_reverse('fastmcp')")
        result = await client.call_tool("text_reverse", {"s": "fastmcp"})
        print(f"  -> {result.data}")

        # from the utils sub server (import_server)
        header("utils_ping()")
        result = await client.call_tool("utils_ping", {})
        print(f"  -> {result.data}")


if __name__ == "__main__":
    asyncio.run(main())