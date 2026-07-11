from pathlib import Path
from urllib.request import url2pathname
from urllib.parse import urlparse, unquote

from fastmcp import FastMCP, Context

mcp = FastMCP("roots")

# Roots -> server asks the Client what scope it has been granted
# A Root is a URI (usually a file:// directory) that the client explicitly
# exposes to the server. It is a Least Privilege boundary:
# - Without roots -> a filesystem server implicitly has access to everything
#                  its process can read
# - With roots -> the client hands over a scoped, declared set of paths,
#               and a well defined server confines itself to them
# Properties:
# - roots are declared by the Client, read by the Server
# - ctx.list_roots() is async -> always await it
# - the client can change roots mid session. Re-read them, don't cache forever

#  Roots are Advisory at the protocol level. The protocol hands the server a
#  list. It does Not stop the server from reading outside that list. Enforcement
#  is entirely the server's own good behaviour
#  Hence, Treat roots like CORS: a cooperative boundary, not a sandbox


# Helper —> turn a file:// root URI into a usable local Path
def _uri_to_path(uri: str) -> Path | None:
    """Convert a file:// URI into a filesystem Path (Windows + POSIX safe)."""
    parsed = urlparse(str(uri))
    if parsed.scheme != "file":
        return None
    
    return Path(url2pathname(unquote(parsed.path)))


# Reading Roots —> basic call
@mcp.tool
async def show_roots(ctx: Context) -> list[str]:
    roots = await ctx.list_roots()   # async -> await it

    # if the client declared no roots, this returns an empty list 
    # it does Not raise. Always handle the empty case
    if not roots:
        await ctx.warning("Client granted no roots -> operating unscoped")
        return []

    # Each root has .uri and an optional human readable .name
    for root in roots:
        await ctx.info(f"Granted root: {root.uri}")

    return [str(root.uri) for root in roots]


# Using Roots to scope work —> list files inside granted dirs only
@mcp.tool
async def list_workspace_files(ctx: Context) -> list[str]:
    """List files, but only inside directories the client granted."""

    # This is the whole point of roots, instead of assuming access to the
    # filesystem, ask what you're allowed to see and stay inside it
    roots = await ctx.list_roots()

    if not roots:
        await ctx.error("No roots granted -> refusing to scan the filesystem")
        return []

    found: list[str] = []

    for root in roots:
        path = _uri_to_path(root.uri)

        if path is None:
            await ctx.warning(f"Skipping non file root: {root.uri}")
            continue

        if not path.is_dir():
            await ctx.warning(f"Root is not a directory: {path}")
            continue

        await ctx.info(f"Scanning {path}")
        # Only descend within the granted root, never above it
        for item in path.iterdir():
            found.append(str(item))

    return found


# Enforcing the Boundary —> refuse paths outside the granted roots
# This is the check that turns roots from "a list that was received" into
# "a boundary that was enforced". Resolve both sides first -> otherwise
# "../../etc/passwd" slips straight through a naive prefix comparison
@mcp.tool
async def read_file(filename: str, ctx: Context) -> str:
    """Read a file, but only if it lives inside a granted root.

    Args:
        filename: Absolute or relative path of the file to read.
    """
    roots = await ctx.list_roots()

    if not roots:
        return "Refused: no roots granted."

    # .resolve() collapses "..", symlinks, and relative segments
    # Without this, a path traversal payload escapes the check
    target = Path(filename).resolve()

    allowed_dirs = [
        p.resolve() for root in roots if (p := _uri_to_path(root.uri)) is not None
    ]

    # is_relative_to() is the correct containment check (Python 3.9+)
    # A naive str(target).startswith(str(root)) would let
    # "/home/user/project-secrets" pass for root "/home/user/project"
    inside = any(target.is_relative_to(d) for d in allowed_dirs)

    if not inside:
        await ctx.error(f"Blocked read outside granted roots: {target}")
        return f"Refused: '{target}' is outside the granted roots."

    await ctx.info(f"Reading {target}")

    try:
        return target.read_text()
    except FileNotFoundError:
        return f"Not found: {target}"


if __name__ == "__main__":
    mcp.run()