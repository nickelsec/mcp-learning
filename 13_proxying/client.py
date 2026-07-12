from fastmcp import Client
import asyncio
from pathlib import Path


# The client talks to the proxy, not the backend
# From out here it looks like an ordinary server -> the client can't tell
# (and doesn't care) that the proxy is forwarding everything to backend.py
# The proxy's tool list mirrors the backend's: greet, add
# Just make sure backend.py is running, then run this client


def header(title: str) -> None:
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


async def main() -> None:
    # connect to the proxy (spawned over stdio from proxy.py)
    # the proxy in turn forwards to the HTTP backend on port 9000
    client = Client(Path(__file__).parent / "proxy.py")

    async with client:
        # the proxy exposes the backend's tools as its own
        header("tools/list (mirrors the backend)")
        tools = await client.list_tools()
        for t in tools:
            print(f"  - {t.name}")

        # calling through the proxy -> forwarded to the backend -> result relayed back
        header("greet('Nikhil')  (forwarded to backend)")
        result = await client.call_tool("greet", {"name": "Nikhil"})
        print(f"  -> {result.data}")

        header("add(2, 3)  (forwarded to backend)")
        result = await client.call_tool("add", {"a": 2, "b": 3})
        print(f"  -> {result.data}")


if __name__ == "__main__":
    asyncio.run(main())