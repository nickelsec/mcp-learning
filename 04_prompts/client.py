from fastmcp import Client
import asyncio
from pathlib import Path


def print_header(title: str) -> None:
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


def print_prompt_result(result) -> None:
    if result.description:
        print(f"Description: {result.description}\n")

    for msg in result.messages:
        print(f"[{msg.role.upper()}]")
        print(f"{msg.content.text}\n")


async def main():
    client = Client(Path(__file__).parent / "server.py")

    async with client:
        # List available prompts 
        print_header("AVAILABLE PROMPTS")
        prompts = await client.list_prompts()
        for p in prompts:
            print(f"- {p.name}: {p.description}")

        # Summarize
        print_header("PROMPT: summarize")
        result = await client.get_prompt("summarize", {"text": "Hi my name is avx"})
        print_prompt_result(result)

        # Explain_error 
        print_header("PROMPT: explain_error")
        result = await client.get_prompt("explain_error", {"error_message": "syntax_error"})
        print_prompt_result(result)

        # Code_review 
        print_header("PROMPT: code_review")
        result = await client.get_prompt("code_review", {"code": "a + b"})
        print_prompt_result(result)


if __name__ == "__main__":
    asyncio.run(main())