from fastmcp import FastMCP, Context
from contextlib import asynccontextmanager
import sys
import logging


# log to stderr —> safe for stdio servers (stdout is the protocol channel)
logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stderr)
log = logging.getLogger("app")


# Lifespan -> run setup Once at startup and teardown Once at shutdown
# The place to open/close shared resources (DB pools, HTTP clients, models)
# that you open once and reuse across every request
# What you yield becomes the "lifespan context", reachable from tools

# Phases:
# - before yield  -> startup, runs once, before any request
# - yield         -> server is live here, handling many requests
# - after yield   -> shutdown, runs once, on stop (incl. Ctrl-C)

# A dummy "shared resource" -> stands in for a real DB pool or httpx.AsyncClient
# something expensive you open Once and reuse everywhere
class FakeDB:
    """Database handle -> just to show open/use/close"""

    def __init__(self):
        self.connected = True

    def query(self, sql: str) -> str:
        return f"[result of: {sql}]"

    def close(self):
        self.connected = False


# the lifespan —> an async context manager handed to FastMCP
@asynccontextmanager
async def lifespan(server: FastMCP):
    # Open shared resources at startup, close them at shutdown
    # Args:
    # - server: The FastMCP instance being started (rarely needed here)
    # Yields:
    # - A dict that becomes the "lifespan context", available to tools for
    # - the whole life of the server
    # startup —> runs Once, before any request
    log.info("[lifespan] startup -> opening database")
    db = FakeDB()

    try:
        # hand the resource to the running server
        # execution "parks" here for the server's entire lifetime
        yield {"db": db}
    finally:
        # shutdown —> runs Once, on stop
        # finally guarantees cleanup even if the server errors
        log.info("[lifespan] shutdown -> closing database")
        db.close()


# attach the lifespan to the server
mcp = FastMCP("lifespan", lifespan=lifespan)


# a tool that uses the lifespan resource
# the connection was opened Once at startup and is shared across every request
# we don't reconnect per call
@mcp.tool
async def lookup(sql: str, ctx: Context) -> str:
    """Run a query against the DB opened in the lifespan.

    Args:
        sql: A dummy SQL string to run.
    """
    # reach the resource yielded by the lifespan
    db = ctx.request_context.lifespan_context["db"]
    return db.query(sql)


if __name__ == "__main__":
    mcp.run()