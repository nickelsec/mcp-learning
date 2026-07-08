from fastmcp import FastMCP

# Create an MCP server
mcp = FastMCP("Hello World")

if __name__ == "__main__":
    # Starts the server using STDIO transport by default
    mcp.run()