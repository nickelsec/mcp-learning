from fastmcp import FastMCP


# Proxying -> a FastMCP server that fronts another MCP server
# The proxy sits in the middle: it forwards every request to a backend server
# and relays the responses back. The client talks to the proxy and never needs
# to know a backend exists

# Use cases:
# - bridge transports -> expose a remote HTTP server as a local stdio one
#                        (or vice versa) so incompatible client/server pairs work
# - add a control layer -> logging, auth, filtering in front of a server you don't own
# - aggregate -> present several backends behind one endpoint

# Properties:
# - FastMCP.as_proxy() builds a proxy from a backend URL (or another server/config)
# - the proxy exposes the backend's tools/resources/prompts as its own
# - the client sees the proxy's surface, which mirrors the backend's

# build a proxy that forwards to the backend running on port 9000
# (start backend.py first, so this URL is live)
proxy = FastMCP.as_proxy(
    "http://127.0.0.1:9000/mcp",
    name="proxy",
)


if __name__ == "__main__":
    # run the proxy on a different port/transport than the backend
    # here: proxy over stdio, backend over HTTP -> a transport Bridge
    # (the client connects to this proxy -> the proxy talks HTTP to the backend)
    proxy.run()