from fastmcp import FastMCP


# Backend server —> the real server that the proxy will sit in front of
# In a real setup this could be a remote server you don't own, or one running
# on a different transport. Here it's a plain local server with a couple tools
# The proxy (proxy.py) forwards requests to this server and relays responses

mcp = FastMCP("backend")


@mcp.tool
def greet(name: str) -> str:
    """Say hello. The proxy will forward calls here."""
    return f"Hello, {name}!"


@mcp.tool
def add(a: int, b: int) -> int:
    """Add two numbers. Also reachable through the proxy."""
    return a + b


if __name__ == "__main__":
    # Run the backend over HTTP so the proxy can reach it by URL.
    mcp.run(transport="streamable-http", host="127.0.0.1", port=9000)