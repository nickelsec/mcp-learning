from fastmcp import FastMCP
from typing import Annotated
from fastmcp.utilities.types import Image
from fastmcp.exceptions import ToolError
from pathlib import Path

mcp = FastMCP("Tools")

# A tool performs an action

# Argument types:
# - str, int, float, bool
# - list and dict
# - Pydantic models
# - Enums
# - Optional and Union types
# FastMCP validates the input automatically

@mcp.tool()
def add(a: int, b: int) -> int:
    # The docstring becomes the tool's description
    # LLMs use it to understand when and how to call the tool
    """Add two integers."""

    # Error handling:
    # - Raise normal Python exceptions for unexpected errors
    # - Raise ToolError for user facing errors (e.g invalid input)
    # - FastMCP converts ToolError into a proper MCP tool error response
    if a == 0 or b == 0:
        raise ToolError("Zero is not allowed as Input.")

    # Return types:
    # - str, int, float, bool
    # - list and dict
    # - Pydantic models
    # - JSON serializable Python objects

    # By default, FastMCP returns Python values as TextContent
    # For better responses, explicitly return MCP content types
    # such as Image, File, Audio, Resource, etc

    # Structured output is automatically returned when the tool
    # returns a Pydantic model or dataclass. FastMCP uses the
    # return type annotation to determine the output schema
    # This makes the data easy for both humans and LLMs to consume
    return a + b

@mcp.tool()
def greet(
    name: Annotated[str, "User's name"],
    greeting: Annotated[str, "Greeting message"] = "Hello",
) -> str:
    """Greet a user."""

    # Providing a default value makes the argument optional
    # 'greeting' is optional because it has a default value
    # Can attach a description to an argument (useful for the LLM)
    # Annotated adds descriptions to parameters / We can also do this using Docstring
    return f"{greeting}, {name}!"

@mcp.tool()
def logo() -> Image:
    # Explicitly return an Image instead of the default TextContent
    return Image(Path(__file__).parent / "logo.png")

if __name__ == "__main__":
    mcp.run()