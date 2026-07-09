import asyncio
from pathlib import Path

from fastmcp import Client
from fastmcp.client.logging import LogMessage


# log_handler —> called once per server side log message
async def log_handler(message: LogMessage) -> None:
    # Handles LogMessage object sent by the server
    # The LogMessage object carries:
    # - message.level -> "debug", "info", "warning", "error"
    # - message.data -> the actual log payload
    
    icons = {"debug": "·", "info": "i", "warning": "!", "error": "x"}
    icon = icons.get(message.level, "?")
    print(f"  [{icon}] {message.level.upper():<7} {message.data}")


def header(title: str) -> None:
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


async def main():
    # Handlers are registered on the Client, not per-call
    client = Client(
        Path(__file__).parent / "server.py",
        log_handler=log_handler
    )

    async with client:
        # Logging
        header("Logging: process_file")
        result = await client.call_tool("process_file", {"filename": "notes.md"})
        print(f"\n  -> {result.data}")

        # State
        # - Each of these is a seperate request with a new Context object,
        # - but state survives between them because state belongs to the
        # - client session, not the Context object
        header("State: login -> whoami -> logout -> whoami")

        result = await client.call_tool("login", {"username": "Nickel"})
        print(f"\n  -> {result.data}")

        result = await client.call_tool("whoami", {})
        print(f"  -> {result.data}")          # remembers "Nickel"

        result = await client.call_tool("logout", {})
        print(f"\n  -> {result.data}")

        result = await client.call_tool("whoami", {})
        print(f"  -> {result.data}")          # forgotten again

        # Nested Context Access
        header("Nested: get_context() from a helper")
        result = await client.call_tool("call_nested", {"text": "hello from deep inside"})
        print(f"\n  -> {result.data}")


if __name__ == "__main__":
    asyncio.run(main())