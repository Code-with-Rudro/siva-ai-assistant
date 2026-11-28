
from datetime import datetime
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from memory import (
    initialize_memory,
    save_memory as save_persistent_memory,
    search_memory as search_persistent_memory
)

mcp = FastMCP("MCP AI Assistant")

# Initialize persistent memory
initialize_memory()

# Local notes directory
BASE_DIR = Path(__file__).parent
NOTES_DIR = BASE_DIR / "data" / "notes"
NOTES_DIR.mkdir(parents=True, exist_ok=True)


@mcp.tool()
def calculator(a: float, b: float, operation: str) -> float:
    """Perform basic mathematical calculations."""

    if operation == "add":
        return a + b
    elif operation == "subtract":
        return a - b
    elif operation == "multiply":
        return a * b
    elif operation == "divide":
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
    else:
        raise ValueError("Unsupported operation")


@mcp.tool()
def get_current_time() -> str:
    """Get the current system date and time."""

    return datetime.now().astimezone().isoformat()


@mcp.tool()
def save_note(note: str) -> str:
    """Save a text note locally."""

    filename = datetime.now().strftime(
        "note_%Y%m%d_%H%M%S_%f.txt"
    )

    file_path = NOTES_DIR / filename
    file_path.write_text(note, encoding="utf-8")

    return f"Note saved successfully: {filename}"


@mcp.tool()
async def remember_information(text: str) -> str:
    """Save important information in persistent AI memory."""

    return await save_persistent_memory(text)


@mcp.tool()
async def recall_information(query: str) -> str:
    """Search persistent AI memory for relevant information."""

    memories = await search_persistent_memory(query)

    if not memories:
        return "No relevant memories found."

    return "\n".join(f"- {memory}" for memory in memories)


if __name__ == "__main__":
    mcp.run(transport="stdio")
