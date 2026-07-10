from dataclasses import dataclass
from typing import Literal

from fastmcp import FastMCP, Context

mcp = FastMCP("elicitation")

# Elicitation —> the server pauses to ask the human for input
# Elicitation asks the client's human to answer
# The tool call suspends mid execution, the client shows a form or
# prompt, the human responds, and the answer flows back into the running tool

# Elicitation use cases:
# - Confirmation before sensitive actions ("are you sure?")
# - Fill in missing arguments without failing and restarting
# - Human-in-the-loop checkpoints the LLM cannot bypass

# Requirements:
# - The Client must register an elicitation_handler
# - Without one, ctx.elicit() fails -> elicitation is opt in on the client
# - ctx.elicit() is async -> always await it

# The three outcomes -> Always handle all three
# - result.action == "accept"   -> user answered; data is in result.data
# - result.action == "decline"  -> user actively said no
# - result.action == "cancel"   -> user dismissed / aborted

# Never assume the data returned back. result.data only exists on "accept"

# No Response type —> a simple confirmation
# - Passing response_type=None asks for a plain accept/decline/cancel
# - with no data payload. Perfect for "are you sure?" gates
@mcp.tool
async def delete_all_records(table: str, ctx: Context) -> str:
    """Delete every record in a table, after a human confirms.

    Args:
        table: Name of the table to wipe.
    """
    result = await ctx.elicit(
        message=f"Delete ALL records from '{table}'? This cannot be undone.",
        response_type=None,   # No data wanted -> just accept / decline / cancel
    )

    # Handle all three outcomes explicitly
    if result.action == "accept":
        await ctx.warning(f"User confirmed deletion of {table}")
        return f"Deleted all records from '{table}'."

    if result.action == "decline":
        return "Deletion declined by user."

    return "Deletion cancelled."


# Scalar Response type —> ask for a single value
# - response_type=str / int / float / bool asks for one typed value
# - The client renders an appropriate input -> FastMCP validates the type
@mcp.tool
async def rename_file(old_name: str, ctx: Context) -> str:
    """Rename a file, asking the user for the new name if not obvious.

    Args:
        old_name: The current filename.
    """
    result = await ctx.elicit(
        message=f"What should '{old_name}' be renamed to?",
        response_type=str,   # result.data will be a str on accept
    )

    if result.action != "accept":
        return "Rename cancelled."

    new_name = result.data
    return f"Renamed '{old_name}' -> '{new_name}'"


# Constrained Choice —> Literal restricts to a fixed set
# - Literal[...] turns the elicitation into a picker/dropdown instead of
# - a free text box. The user can only pick one of the listed values
@mcp.tool
async def set_log_level(ctx: Context) -> str:
    """Ask the user to pick a log level from a fixed set."""
    result = await ctx.elicit(
        message="Which log level should the server use?",
        response_type=Literal["debug", "info", "warning", "error"],
    )

    if result.action != "accept":
        return "No change made."

    return f"Log level set to: {result.data}"


# Structured Response type —> ask for multiple fields at once
# - A dataclass (or Pydantic model) becomes a multi field form
# - Field types drive the input widgets, defaults make fields optional
# - Keep it flat -> nested objects are not well supported
@dataclass
class DeployConfig:
    """This shape becomes the form the user fills in."""
    environment: Literal["staging", "production"]   # -> dropdown
    replicas: int                                   # -> number input
    notify_team: bool = True                        # -> checkbox, defaults on
    note: str = ""                                  # -> optional text field


@mcp.tool
async def deploy(service: str, ctx: Context) -> str:
    """Deploy a service, collecting deployment options from the user.

    Args:
        service: Name of the service to deploy.
    """
    result = await ctx.elicit(
        message=f"Configure deployment for '{service}':",
        response_type=DeployConfig,   # -> result.data is a DeployConfig
    )

    if result.action != "accept":
        return "Deployment cancelled."

    cfg = result.data   # typed -> cfg.environment, cfg.replicas, etc

    # A second confirmation for production
    if cfg.environment == "production":
        confirm = await ctx.elicit(
            message=f"'{service}' -> PRODUCTION with {cfg.replicas} replicas. Proceed?",
            response_type=None,
        )
        if confirm.action != "accept":
            return "Production deployment aborted."

    await ctx.info(f"Deploying {service} to {cfg.environment}")

    return (
        f"Deployed '{service}' to {cfg.environment} "
        f"({cfg.replicas} replicas, notify={cfg.notify_team})"
        + (f" — note: {cfg.note}" if cfg.note else "")
    )


if __name__ == "__main__":
    mcp.run()