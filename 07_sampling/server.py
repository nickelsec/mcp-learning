from fastmcp import FastMCP, Context
from mcp.types import SamplingMessage, TextContent


mcp = FastMCP("sampling")

# Sampling —> the server asks the Client's LLM to generate text
# Normally the flow is: client's LLM -> calls your tool.
# Sampling Inverts that, tool -> asks the client's LLM to generate.

# Properties:
# - The server needs no API key and no model of its own
# - The client chooses the model, pays for tokens, and can inspect/reject
# - Enables agentic tools: "fetch data -> have the LLM interpret it -> return"

# Requirements:
# - the Client must register a sampling_handler
# - if it doesn't, ctx.sample() fails -> sampling is opt in on the client
# - ctx.sample() is async -> always await it

# Basic Sampling —> one prompt in, generated text out
@mcp.tool
async def summarize_text(text: str, ctx: Context) -> str:
    """Summarize text by delegating generation to the client's LLM.
 
    Args:
        text: The content to summarize.
    """
    response = await ctx.sample(
        # becomes [{"role": "user", "content": "Summarize this..."}]
        messages=f"Summarize this in one sentence:\n\n{text}",
 
        # system_prompt is separate -> it is not a turn in the conversation
        system_prompt="You are a concise summarization assistant.",
        max_tokens=100,
    )
 
    # returns a content block 
    return response.text
 

@mcp.tool
async def continue_story(opening: str, ctx: Context) -> str:
    """Continue a story, passing two separate user turns.
 
    Args:
        opening: The opening line of the story to continue.
    """
    response = await ctx.sample(
        # List of strings
        # -> two consecutive role="user" messages
        messages=[
            "Write one more sentence continuing this story.",
            opening,
        ],
        system_prompt="You are a creative fiction writer. Be vivid but brief.",
        max_tokens=150,
        temperature=0.9,  # higher -> more creative variation
    )
 
    return response.text
 
# Sampling as a sub step —> tool does work, then LLM interprets it
# This is the real power of sampling: the tool does deterministic work
# (here, trivial parsing) and then hands off the judgement part to the
# model without the server owning any model credentials
@mcp.tool
async def analyze_log(log_line: str, ctx: Context) -> str:
    """Classify a log line's severity, using a few shot example.

    Args:
        log_line: A single raw log line to analyze.
    """
    await ctx.info(f"Analyzing: {log_line[:40]}...")
 
    response = await ctx.sample(
        # a list of SamplingMessage objects
        messages=[
            # few shot: show one example exchange...
            SamplingMessage(
                role="user",
                content=TextContent(type="text", text="Classify: disk usage at 80%"),
            ),
            SamplingMessage(
                role="assistant",  # <- only reachable via SamplingMessage
                content=TextContent(type="text", text="WARNING"),
            ),
            # then the real question, in the same format
            SamplingMessage(
                role="user",
                content=TextContent(type="text", text=f"Classify: {log_line}"),
            ),
        ],
        system_prompt=(
            "You are a log triage assistant. Reply with exactly one word: "
            "INFO, WARNING, or CRITICAL."
        ),
        max_tokens=10,
        temperature=0.0,  # deterministic -> we want a label, not creativity
    )
 
    severity = response.text.strip()
    await ctx.info(f"LLM classified it as: {severity}")
 
    return f"Severity: {severity}"
 
 
if __name__ == "__main__":
    mcp.run()