import asyncio
from pathlib import Path

from fastmcp import Client
from fastmcp.client.logging import LogMessage

# The client declares the roots. The server can only ever read the 
# list the client chose to expose.

# Two ways to declare them:
# - Static  -> roots=[...] on the Client
# - Dynamic -> roots=callable re-evaluated each time the server asks

# Static Roots —> a fixed list, declared once
# Must be URIs, not bare paths. Path.as_uri() builds a correct file:// URI
WORKSPACE: Path = Path(__file__).parent.resolve()

STATIC_ROOTS: list[str] = [WORKSPACE.as_uri()]


# Dynamic Roots —> a callback, re-evaluated on every server request
async def roots_callback(ctx) -> list[str]:
    # Return the roots to expose, computed fresh each time the server asks
    # ctx -> The client-side request context (metadata about the server's
    #        list_roots request). NOT the server's Context object
    # Returns: A list of root URIs. Returning [] means "you get nothing"
    # Use a callback when scope depends on runtime state -> e.g. which
    # project the user currently has open. A static list can't change
    
    print("  [client] server asked for roots -> computing them now")
    return [WORKSPACE.as_uri()]


async def log_handler(message: LogMessage) -> None:
    text = message.data.get("msg") if isinstance(message.data, dict) else message.data
    print(f"[{message.level.upper():<7}] {text}")


def header(title: str) -> None:
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


async def main() -> None:

    client: Client = Client(
        Path(__file__).parent / "server.py",
        # Swap STATIC_ROOTS for roots_callback to see the dynamic form 
        # the server code doesn't change at all either way
        roots=STATIC_ROOTS,
        log_handler=log_handler,
    )

    async with client:
        # The server reads what it was granted 
        header("show_roots")
        result = await client.call_tool("show_roots", {})
        for uri in result.data:
            print(f"  -> {uri}")

        # The server scopes its work to those roots 
        header("list_workspace_files")
        result = await client.call_tool("list_workspace_files", {})
        for f in result.data:
            print(f"  -> {f}")

        # Reading inside the granted root -> allowed 
        header("read_file  (inside root -> allowed)")
        inside: Path = WORKSPACE / "server.py"
        result = await client.call_tool("read_file", {"filename": str(inside)})
        print(f"\n  -> {len(str(result.data))} chars read")

        # Reading outside the granted root -> refused 
        # The server enforces this itself, using is_relative_to() after
        # .resolve(). Nothing in the protocol stopped it
        header("read_file  (outside root -> refused)")
        outside: str = "/etc/passwd"
        result = await client.call_tool("read_file", {"filename": outside})
        print(f"\n  -> {result.data}")

        # Path traversal -> also refused 
        # ".." segments are collapsed by .resolve() before the containment
        # check, so this lands outside the root and is blocked
        header("read_file  (traversal attempt -> refused)")
        traversal: str = str(WORKSPACE / ".." / ".." / "etc" / "passwd")
        result = await client.call_tool("read_file", {"filename": traversal})
        print(f"\n  -> {result.data}")


if __name__ == "__main__":
    asyncio.run(main())