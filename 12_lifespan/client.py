from fastmcp import Client
import asyncio
from pathlib import Path


# Lifespan is entirely a Server concern -> nothing to configure client side

def header(title: str) -> None:
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


async def main() -> None:
    client = Client(Path(__file__).parent / "server.py")

    # Entering the context connects -> triggers the lifespan Startup
    async with client:
        # first call -> uses the shared DB opened once at startup
        header("lookup('SELECT 1')")
        result = await client.call_tool("lookup", {"sql": "SELECT 1"})
        print(f"  -> {result.data}")

        # second call -> same db object, no reconnect
        header("lookup('SELECT * FROM users')")
        result = await client.call_tool("lookup", {"sql": "SELECT * FROM users"})
        print(f"  -> {result.data}")

    print("\n(client disconnected -> hit Ctrl-C in the server to fire shutdown)")


if __name__ == "__main__":
    asyncio.run(main())