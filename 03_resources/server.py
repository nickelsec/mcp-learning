from datetime import datetime
from fastmcp import FastMCP
from fastmcp.resources import TextResource

mcp = FastMCP("Resources")

# Static Resource:
# - Added programmatically using mcp.add_resource()
# - Has a fixed URI and fixed content
# - Best for documentation, configuration, reference data
# - Resource classes:
#   - TextResource
#   - BinaryResource
#   - FileResource
#   - HttpResource
#   - DirectoryResource
mcp.add_resource(
    TextResource(
        uri="docs://getting-started",      
        name="Getting Started",
        description="Introduction to FastMCP",
        text="Welcome to FastMCP!",
        tags={"docs", "guide"},
    )
)

# Dynamic Resource:
# - Fixed URI
# - Content is generated every time the resource is requested
# - Best for status, metrics, database queries, etc
@mcp.resource("status://server")
def server_status():
    """Returns the server status."""
    return {
        "status": "Running",
        "time": datetime.now().isoformat(),
    }

# Resource Template:
# - URI contains variables
# - The variables gets extracted and passed to the function
# - Best for parameterized resources
# - Wildcards: files://{path*} 
#   - files://docs/python/intro.md -> variable will be docs/python/intro.md
# - Query Params: search://items{?query} 
#   - Pass optional values, it must be a deafult argument
@mcp.resource("user://{name}")
def user(name: str):
    """Returns a simple message"""
    return {
        "message": f"Hello {name}!"
    }

# Error handling:
# - ResourceError -> Expected, user-facing errors (missing file, invalid resource, not found, etc)
# - Python exceptions (ValueError, RuntimeError, etc) -> Unexpected bugs or internal failures


if __name__ == "__main__":
    mcp.run()