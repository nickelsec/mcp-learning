import asyncio
from pathlib import Path

from fastmcp import Client
from fastmcp.client.sampling import (
    SamplingMessage,
    SamplingParams,
    RequestContext
)

# The client must provide a sampling_handler. When the server calls
# ctx.sample(), FastMCP routes the request here -> this function is where
# the LLM actually runs

# This is the control point -> the client sees exactly what the server is asking
# the model to generate, and can inspect, modify, log, or refuse it.

# sampling_handler —> where the client's LLM is actually invoked
async def sampling_handler(messages: list[SamplingMessage], params: SamplingParams, ctx: RequestContext) -> str:
    # Args:
    # - messages: List of SamplingMessage objects the server wants generated
    #       from. Each has role and content. Even if the server passed a plain string, it arrives here
    #       already normalized into a list of SamplingMessage.
    # - params: SamplingParams -> carries systemPrompt, maxTokens,
    #       temperature, and model preferences the server requested.
    # - ctx: The client side request context (RequestContext)
    #       it carries metadata about the incoming request from the server

    # Returns:
    #     The generated text as a string. FastMCP wraps it into the content
    #     block the server receives back from ctx.sample()

    # Inspect what the server is asking for
    print("\n  +-- SERVER REQUESTED SAMPLING -------------------")
    if params.systemPrompt:
        print(f"  | system: {params.systemPrompt}")
    for m in messages:
        print(f"  | {m.role}: {m.content.text[:65]}")
    print(f"  | max_tokens: {params.maxTokens}")
    print("  +-----------------------------------------------")

    # Where you'd call a real model 
    # from anthropic import AsyncAnthropic
    # llm = AsyncAnthropic()
    # resp = await llm.messages.create(
    #     model="claude-sonnet-4-6",
    #     max_tokens=params.maxTokens,
    #     system=params.systemPrompt or "",
    #     messages=[{"role": m.role, "content": m.content.text} for m in messages],
    # )
    # return resp.content[0].text

    # In this case, return dummy responses instead
    first_text = messages[0].content.text.lower()

    if "summarize" in first_text:
        return "A short, stubbed summary of the provided text."
    if "classify" in first_text:
        return "CRITICAL"
    return "And then the sky turned an impossible shade of green."


async def log_handler(message) -> None:
    # message.data is a dict like {"msg": "...", "extra": None}
    text = message.data.get("msg") if isinstance(message.data, dict) else message.data
    print(f"  [{message.level.upper()}] {text}")


def header(title: str) -> None:
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


async def main():
    # Without sampling_handler, every ctx.sample() on the server fails
    client = Client(
        Path(__file__).parent / "server.py",
        sampling_handler=sampling_handler,
        log_handler=log_handler,
    )

    async with client:
        # Plain string -> one user message 
        header("summarize_text  (messages = str)")
        result = await client.call_tool(
            "summarize_text",
            {"text": "MCP is a protocol that lets LLMs talk to external tools."},
        )
        print(f"\n  -> {result.data}")

        # List of strings -> two user messages 
        header("continue_story  (messages = list[str])")
        result = await client.call_tool(
            "continue_story",
            {"opening": "The last MCP server on Earth went quiet at 3am."},
        )
        print(f"\n  -> {result.data}")

        # List of SamplingMessage -> few shot with assistant
        header("analyze_log  (messages = list[SamplingMessage])")
        result = await client.call_tool(
            "analyze_log",
            {"log_line": "ERROR: unauthenticated access to /admin from 10.0.0.4"},
        )
        print(f"\n  -> {result.data}")


if __name__ == "__main__":
    asyncio.run(main())