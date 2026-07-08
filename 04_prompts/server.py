from fastmcp import FastMCP
from fastmcp.prompts import Message, PromptResult


mcp = FastMCP("prompts")

# Prompts are reusable, parameterized message templates
# Simplest prompt: return a plain string
# FastMCP auto wraps a str into a single role="user" Message
@mcp.prompt()
def summarize(text: str, max_words: int = 50) -> str:
    """Summarize content provided.
 
    Args:
        text: The content to summarize.
        max_words: Target length of the summary.
    """
    return f"Please summarize the following text in under {max_words} words:\n\n{text}"


# Multi-turn / few-shot prompt: list[Message] 
# Each Message -> one conversation turn, role = "user" or "assistant"
# Used here to script an example turn before the real request
@mcp.prompt()
def code_review(code: str, language: str = "python") -> list[Message]:
    """reviews python code snippets
    
    Args:
        code: The source code snippet to review.
        language: Programming language, used for syntax framing.
    """
    return [
        Message(
            role="user",
            content="Review this Python snippet:\n\ndef add(a,b): return a+b",
        ),
        Message(
            role="assistant",  
            content=(
                "Findings:\n"
                "- Missing type hints on `a` and `b`.\n"
                "- No docstring.\n"
                "- Style: fine otherwise, PEP 8 spacing around operators OK.\n"
                "Verdict: Minor, non-blocking."
            ),
        ),
        Message(
            role="user",
            content=f"Now review this {language} snippet in the same format:\n\n{code}",
        ),
    ]


# PromptResult: umbrella type (str | Message | list[Message]) 
# Use when return shape varies by branch, here it's just a list[Message]
@mcp.prompt()
def explain_error(error_message: str) -> PromptResult:
    """Explain a given error message.

    Args:
        error_message: The raw error text to explain.
    """
    return [
        Message(
            role="user",
            content=f"Explain this error in simple terms and suggest a fix:\n\n{error_message}",
        )
    ]


if __name__ == "__main__":
    mcp.run()