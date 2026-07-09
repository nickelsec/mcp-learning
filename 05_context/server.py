import asyncio
from fastmcp import FastMCP, Context
from fastmcp.server.dependencies import get_context


mcp = FastMCP("context")


# Context -> Provides access to underlying server functionality (logging, state,
# progress, sampling, elicitation) from inside a tool/resource/prompt

# Properties:
# - Server side only -> the client never sees or passes it
# - Request scoped -> each request gets a new Context object
# - Only valid inside a request -> using it outside raises an error
# - All context methods are async -> always await them

@mcp.tool
async def process_file(filename: str, ctx: Context) -> str:
    """Process a file, demonstrating the four logging levels.

    Args:
        filename: Name of the file to process.
    """
    # ctx is not in the tool's JSON schema -> the LLM never sees it and never
    # passes it. FastMCP injects it automatically based on the type hint

    # Four log levels (debug, info, warning, error), streamed to the client in real time
    # Client side, each arrives as a LogMessage object handled by the
    # client's log_handler (see client.py)
    await ctx.debug(f"Starting to process {filename}")   # verbose detail
    await ctx.info(f"Processing {filename}")             # normal status

    if not filename.endswith(".txt"):
        await ctx.warning("Non-.txt file, results may vary")  # recoverable

    if not filename:
        await ctx.error("Empty filename supplied")            # failure

    # Request metadata -> unique per request, since each request gets its
    # own fresh Context object
    await ctx.info(f"Handling request {ctx.request_id}")

    return f"Processed {filename}"


# State -> data that persists across requests
# - The Context object changes every request, but the state it points at
# - persists. State is unique per client (each connected client gets its own),
# - so two clients never see each other's state.
# - Methods: set_state(key, value) / get_state(key) / delete_state(key)

@mcp.tool
async def login(username: str, ctx: Context) -> str:
    """Store the username in state so later requests can read it.

    Args:
        username: Name to remember for this client session.
    """
    await ctx.set_state("username", username)
    await ctx.info(f"Stored username in state: {username}")
    return f"Logged in as {username}"


@mcp.tool
async def whoami(ctx: Context) -> str:
    """Read the username back from state."""

    # This is a different request with a different Context object -> but the
    # state set by login is still there, because state outlives the object
    username = await ctx.get_state("username")

    if username is None:
        await ctx.warning("No username in state call login first")
        return "Not logged in."

    return f"You are {username}"


@mcp.tool
async def logout(ctx: Context) -> str:
    """Clear the stored username by deleting it."""
    await ctx.delete_state("username")
    await ctx.info("Deleted username from state")
    return "Logged out"


# Accessing Context from Nested Code —> get_context() method
# - If a helper function deep in the call stack needs Context
# - It only works inside an active request -> calling it outside raises

async def _nested_helper(message: str) -> None:
    #A helper with no ctx parameter -> it fetches the current one itself
    ctx = get_context()          # grabs the Context for the active request
    await ctx.info(f"[nested] {message}")


@mcp.tool
async def call_nested(text: str) -> str:
    """Reaching the Context from a nested function.

    Args:
        text: Message to log from inside the nested helper.
    """

    # Note this tool has no ctx parameter at all -> the helper retrieves it
    await _nested_helper(text)
    return f"Nested helper logged: {text}"


if __name__ == "__main__":
    mcp.run()