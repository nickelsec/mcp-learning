import logging
import time

from fastmcp import FastMCP
from fastmcp.server.middleware import Middleware, MiddlewareContext
from fastmcp.exceptions import ToolError

# Middleware —> logic that wraps Every request through the server
# A tool/resource/prompt handles one kind of request. Middleware wraps all of
# them -> a single place for cross cutting concerns instead of repeating the
# same code in every tool:
# - logging / auditing every call
# - timing / metrics
# - rate limiting
# - auth checks
# - rewriting or rejecting requests before they reach a handler
# For stdio servers -> log to STDERR, never to STDOUT

# Basic model: an Onion. A request travels inward through each middleware to
# the handler, then the response travels back outward through them in reverse
# request  ->  MW1  ->  MW2  ->  [ handler ]  ->  MW2  ->  MW1  ->  response

#  You often don't need to write your own -> FastMCP ships built in middleware
#    from fastmcp.server.middleware.logging import LoggingMiddleware
#    from fastmcp.server.middleware.timing import TimingMiddleware
#    from fastmcp.server.middleware.rate_limiting import RateLimitingMiddleware
#    from fastmcp.server.middleware.error_handling import ErrorHandlingMiddleware

#    mcp.add_middleware(LoggingMiddleware()) # done -> logs every request

#  The hand rolled versions below are just to understand the mechanism. In real code,
#  prefer the built ins for logging/timing/rate-limiting and only write custom
#  middleware for logic the built-ins don't cover (like the blocklist here)

# logging.basicConfig writes to STDERR by default -> safe for stdio servers
logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger("middleware")

#  Middleware Hooks —> override the most specific one that fits
#  Signature (all hooks): async def hook(self, context, call_next)
#  before -> await call_next(context) -> after; skip call_next = block it
#  - on_message -> every message (requests + notifications) — broad logging
#  - on_request -> every message expecting a response — timing, IDs
#  - on_notification -> notifications only (progress, cancel)
#  - on_call_tool -> a tool call — context.message.name / .arguments
#  - on_read_resource -> a resource read — context.message.uri
#  - on_get_prompt -> a prompt fetch — context.message.name
#  - on_list_tools -> tool listing - filter/hide items from discovery
#  - on_list_resources -> resource listing (e.g. hide admin tools)
#  - on_list_prompts -> prompt listing   

# Middleware 1 —> logging: fires on every message
class LoggingMiddleware(Middleware):
    async def on_message(self, context: MiddlewareContext, call_next):
        # Args:
        # - context: Info about this request -> context.method is the MCP
        #   method (e.g. "tools/call"), context.message is the payload
        # - call_next: The "continue inward" handoff. Await it to pass the
        #   request on, its return value is the response coming back out
        
        # Before the handler runs
        log.info(f"--> {context.method}")

        result = await call_next(context) # continue inward

        # After the handler returns
        log.info(f"<-- {context.method} done")

        return result # pass the response back outward


# Middleware 2 —> timing: only tool calls
class TimingMiddleware(Middleware):
    # Measure how long each tool call take
    async def on_call_tool(self, context: MiddlewareContext, call_next):
        tool_name = context.message.name # the tool being invoked
        start = time.perf_counter()

        try:
            return await call_next(context)
        finally:
            # finally -> we still record timing even if the tool raised.
            elapsed_ms = (time.perf_counter() - start) * 1000
            log.info(f"{tool_name} took {elapsed_ms:.1f}ms")


# Middleware 3 —> a gate that short circuit before the handler runs
class BlocklistMiddleware(Middleware):
    # Reject calls to named tools before they execute.

    def __init__(self, blocked: set[str]):
        self.blocked = blocked

    async def on_call_tool(self, context: MiddlewareContext, call_next):
        tool_name = context.message.name

        if tool_name in self.blocked:
            # Short circuit -> raise instead of calling call_next
            # The handler is never reached
            log.warning(f"BLOCKED {tool_name}")
            raise ToolError(f"Tool '{tool_name}' is disabled by policy.")

        return await call_next(context)   # allowed -> continue


mcp = FastMCP("middleware")

# Registration order -> First added is Outermost.
# Request flows: Logging -> Timing -> Blocklist -> handler,
# response flows back out in reverse.
mcp.add_middleware(LoggingMiddleware())
mcp.add_middleware(TimingMiddleware())
mcp.add_middleware(BlocklistMiddleware(blocked={"dangerous_tool"}))


@mcp.tool
def add(a: int, b: int) -> int:
    """A normal tool -> watch the middleware wrap it in the stderr output."""
    return a + b


@mcp.tool
def slow_square(n: int) -> int:
    """A deliberately slow tool, so TimingMiddleware shows a real number."""
    total = 0
    for _ in range(2_000_000):
        total += 1 # busy work to burn measurable time
    return n * n


@mcp.tool
def dangerous_tool() -> str:
    """This tool is on the blocklist -> it should never actually run."""
    # If you ever see its return value, the BlocklistMiddleware failed
    return "If you can read this, the blocklist did not work!"


if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8000)