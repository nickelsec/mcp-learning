from fastmcp import FastMCP
import asyncio


# Server Composition -> build small focused sub servers and combine them into one parent
# Instead of one giant server, each sub server owns its own tools/resources/prompts
# and the parent exposes them all. Keeps large codebases maintainable

# mount() vs import_server() -> the two ways to combine
# - mcp.mount(sub, prefix="x") -> Live link. sub stays a separate object,
#                                 the parent delegates matching calls at runtime
#                                 later changes to sub are reflected
# - await mcp.import_server(sub, "x") -> Copy at setup. sub's components are copied
#                                        into the parent once. later changes NOT reflected
#                                        async -> must be awaited

# prefix —> namespaces the combined set
# - a tool "add" mounted under "math" becomes "math_add"
# - lets two sub servers both define "add" without colliding


# Sub server A —> math. self contained, unaware it will be composed
math_server = FastMCP("math")

@math_server.tool
def add(a: int, b: int) -> int:
    """Add two numbers."""
    # Becomes math_add once mounted under math
    return a + b

@math_server.tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    # Becomes math_multiply
    return a * b


# Sub server B —> text. also standalone
text_server = FastMCP("text")

@text_server.tool
def shout(s: str) -> str:
    """Uppercase a string."""
    # Becomes text_shout
    return s.upper()

@text_server.tool
def reverse(s: str) -> str:
    """Reverse a string."""
    # Becomes text_reverse
    return s[::-1]


# Sub server C —> utils. mounted a Different way to contrast the two APIs
utils_server = FastMCP("utils")

@utils_server.tool
def ping() -> str:
    """Health check."""
    # Becomes utils_ping (via import_server)
    return "pong"


# Parent server —> compose the sub servers
mcp = FastMCP("composition")

# mount() —> Live link, synchronous
# a "math_*"" / "text_*"" request is delegated to the sub server at call time
mcp.mount(math_server, prefix="math")
mcp.mount(text_server, prefix="text")


# import_server() —> Copy at setup, async
# its tools are copied into the parent once. because it's async it can't run
# at import time, so we wrap it in an async function below
async def compose() -> None:
    # Do the async part of composition (import_server) before serving
    await mcp.import_server(utils_server, prefix="utils")


if __name__ == "__main__":
    # run the async import_server step first, then start the server
    asyncio.run(compose())
    mcp.run()