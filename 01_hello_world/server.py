from fastmcp import FastMCP

# Create an MCP server
mcp = FastMCP("Hello World")

# MCP consists of two layer, this keep the tool schemas independent of delivery:
# - Data layer -> the messages (JSON-RPC) — tools, schemas, args, results
# - Transport layer -> the pipe they travel over (just moves bytes, never reshapes)
# Swap the transport and every tool's schema stays identical, only mcp.run() changes

# Transports:
# - stdio (default) -> mcp.run() -> local; client spawns server; don't print() to stdout
# - streamable-http -> mcp.run(transport="streamable-http", host="127.0.0.1", port=8000) -> networked; connect to http://host:port/mcp
# - sse -> mcp.run(transport="sse", port=8000) -> legacy HTTP streaming; prefer streamable-http

if __name__ == "__main__":
    # Starts the server using STDIO transport by default
    mcp.run()