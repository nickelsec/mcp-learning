import asyncio
from pathlib import Path
from typing import Any

from fastmcp import Client
from fastmcp.client.elicitation import (
    ElicitResult,
    ElicitRequestParams,
    RequestContext
)


# The client must provide an elicitation_handler. When the server calls
# ctx.elicit(), FastMCP routes it here -> this is where a real client would
# show a dialog, form, or prompt to the human
async def elicitation_handler(message: str, response_type: type[Any] | None, params: ElicitRequestParams, ctx: RequestContext):
    # Args:
    # - message: The question text the server wants shown to the human
    # - response_type: The dataclass FastMCP built from the server's
    #   requested schema -> or None when the server asked for a bare
    #   accept/decline/cancel with no data
    # - params: The raw ElicitRequestParams, including the JSON schema of
    #   the requested response.
    # - ctx: The Client side request context (metadata about the server's
    #   incoming request). Not the same as the server's Context object

    # Returns Either: 
    # - An instance of response_type -> implicitly means "accept"
    # - ElicitResult(action="accept") -> for response_type None
    # - ElicitResult(action="decline") -> user said no
    # - ElicitResult(action="cancel") -> user dismissed the prompt

          
    print("\n  +-- SERVER IS ASKING THE USER -------------------")
    print(f"  | {message}")

    # Case A: no data requested -> just accept/decline/cancel
    if response_type is None:
        print("  | (confirmation only -> no data requested)")
        print("  +-----------------------------------------------")

        # A real client would prompt the human here, e.g:
        #     answer = input("confirm? [y/N] ").strip().lower()
        #     if answer != "y":
        #         return ElicitResult(action="decline")
        # Here we just auto accept so the script runs unattended

        print("  [test] auto-accepting")
        return ElicitResult(action="accept") # <- Explicit accept

    # Case B: data requested -> build an instance of response_type 
    # response_type is a dataclass FastMCP generated from the server's
    # schema. Its fields tell you exactly what to ask the human for
    fields = params.requestedSchema.get("properties", {})
    print(f"  | requested fields: {list(fields.keys())}")
    print("  +-----------------------------------------------")

    # A real client would render a form from fields and collect input
    # Here we fabricate dummy answers just for testing purposes
    # For a scalar request (response_type=str/int/Literal), FastMCP
    # still wraps it in a dataclass with a single "value" field
    
    kwargs = {}
    for name, spec in fields.items():
        kwargs[name] = _fake_value(name, spec)

    print(f"  [test] responding with: {kwargs}")
    return response_type(**kwargs) # <- Implicit accept


def _fake_value(name: str, spec: dict):
    """Produce a stand-in answer for one requested field, based on its schema."""
    # Constrained choice (Literal / enum) -> pick the first allowed value
    if "enum" in spec:
        return spec["enum"][0]

    match spec.get("type"):
        case "integer":
            return 3
        case "number":
            return 1.0
        case "boolean":
            return True
        case _:
            return f"test_{name}"


def header(title: str) -> None:
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


async def log_handler(message) -> None:
    text = message.data.get("msg") if isinstance(message.data, dict) else message.data
    print(f"  [{message.level.upper()}] {text}")


async def main():
    # Without elicitation_handler, every ctx.elicit() on the server fails
    client = Client(
        Path(__file__).parent / "server.py",
        elicitation_handler=elicitation_handler,
        log_handler=log_handler,
    )

    async with client:
        # Bare confirmation (response_type=None) 
        header("delete_all_records  (confirmation only)")
        result = await client.call_tool("delete_all_records", {"table": "users"})
        print(f"\n  -> {result.data}")

        # Single scalar value (response_type=str)
        header("rename_file  (scalar: str)")
        result = await client.call_tool("rename_file", {"old_name": "draft.txt"})
        print(f"\n  -> {result.data}")

        # Constrained choice (response_type=Literal[...])
        header("set_log_level  (constrained choice)")
        result = await client.call_tool("set_log_level", {})
        print(f"\n  -> {result.data}")

        # Structured form (response_type=dataclass)
        # This one elicits twice, once for the form, once for the production confirmation
        header("deploy  (structured form + nested confirmation)")
        result = await client.call_tool("deploy", {"service": "api-gateway"})
        print(f"\n  -> {result.data}")


if __name__ == "__main__":
    asyncio.run(main())