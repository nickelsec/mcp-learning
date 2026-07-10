from fastmcp import FastMCP, Context
import asyncio

mcp = FastMCP("progress")

@mcp.tool
async def batch_process(items: int, ctx: Context) -> str:
    """Process N items, streaming both progress and logs to the client."""
    for i in range(items):
        # progress -> current out of total -> drives a progress bar client side
        await ctx.report_progress(progress=i + 1, total=items)

        # logs -> human readable status at the appropriate level
        if i % 10 == 0:
            await ctx.info(f"Processed {i + 1}/{items} items")

        await asyncio.sleep(0.05)  # simulate work

    return f"Done processed {items} items."

if __name__ == "__main__":
    mcp.run()