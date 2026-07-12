# MCP Basics

Learning the Model Context Protocol from the ground up using
[FastMCP](https://github.com/jlowin/fastmcp). Each numbered folder is one
concept, a `server.py` (and usually a `client.py` to go with it), with
comments scattered around explaining what's going on.

## Requirements

- Python >= 3.14
- [uv](https://docs.astral.sh/uv/) for dependencies 

## Clone it

```bash
git clone https://github.com/nickelsec/mcp-learning.git
cd mcp-learning
```

## Setup

```bash
uv sync
```

## Running a lesson

Most lessons have a server and a client. For stdio lessons, just run the
client and it spawns the server itself:

```bash
uv run 02_tools/client.py  # spawns the server over stdio
```

Some lessons run over HTTP instead. Those need the server started in its own
terminal first, then the client in a second:

```bash
uv run 10_middleware/server.py  # terminal 1 —> starts the HTTP server
uv run 10_middleware/client.py  # terminal 2 —> connects to it
```

## Lessons

| # | Folder | Concept |
|---|--------|---------|
| 01 | [01_hello_world](01_hello_world) | Minimal server, transports overview (stdio / streamable-http / sse) |
| 02 | [02_tools](02_tools) | Tools: typed arguments, return types, images, error handling |
| 03 | [03_resources](03_resources) | Static and dynamic resources (`TextResource`, `FileResource`, etc.) |
| 04 | [04_prompts](04_prompts) | Reusable, parameterized prompt templates |
| 05 | [05_context](05_context) | `Context`: logging, request-scoped server access from handlers |
| 06 | [06_progress](06_progress) | Streaming progress updates during long-running tools |
| 07 | [07_sampling](07_sampling) | Sampling: server asks the client's LLM to generate text |
| 08 | [08_elicitation](08_elicitation) | Elicitation: server pauses to ask the human for input |
| 09 | [09_roots](09_roots) | Roots: client-declared filesystem scope, least-privilege access |
| 10 | [10_middleware](10_middleware) | Middleware: cross-cutting logic wrapping every request |
| 11 | [11_composition](11_composition) | Composing sub-servers into one parent (`mount` vs `import_server`) |
| 12 | [12_lifespan](12_lifespan) | Lifespan: startup/shutdown hooks and shared resources |
| 13 | [13_proxying](13_proxying) | Proxying: fronting another MCP server, bridging transports |

## Notes

- Lessons build on each other conceptually but each folder runs on its own,
  so feel free to jump around.
- Mostly following the official MCP/FastMCP docs while poking at things
  myself, so expect rough edges here and there.
