import asyncio
from pathlib import Path

from fastmcp import Client
from fastmcp.client.logging import LogMessage


# The client receives progress updates via a progress_handler, registered on
# the Client (not per call). The server's ctx.report_progress(progress, total, message)
# calls arrive here in real time
# Called once per ctx.report_progress() on the server

# Args:
# - progress: Current step (e.g. 7)
# - total: Total steps, if the server sent one (e.g. 100)
# - message: Optional text the server attached to this update

async def progress_handler(
    progress: float,
    total: float | None,
    message: str | None,
) -> None:    
    if total:
        pct = int((progress / total) * 100)
        filled = pct // 5
        bar = "#" * filled + "-" * (20 - filled)
        print(f"\r  [{bar}] {pct:>3}%  ({int(progress)}/{int(total)})", end="", flush=True)
    else:
        print(f"\r  progress: {progress}", end="", flush=True)


async def log_handler(message: LogMessage) -> None:
    # Handles LogMessage object sent by the server
    print(f"\n  [{message.level.upper()}] {message.data}")


async def main():
    client = Client(
        Path(__file__).parent / "server.py",
        progress_handler=progress_handler,
        log_handler=log_handler,
    )

    async with client:
        print("=" * 60)
        print("Running batch_process(items=30)")
        print("=" * 60)
        result = await client.call_tool("batch_process", {"items": 30})
        print(f"\n\n  -> {result.data}")


if __name__ == "__main__":
    asyncio.run(main())