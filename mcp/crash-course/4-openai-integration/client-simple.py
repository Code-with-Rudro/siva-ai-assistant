
import asyncio
import json
import sys
from pathlib import Path
from contextlib import AsyncExitStack
from typing import Any, Dict, List

import nest_asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AsyncOpenAI

# Project directory
SCRIPT_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()

nest_asyncio.apply()

# Connect to local Ollama using its OpenAI-compatible API
openai_client = AsyncOpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

model = "qwen2.5:7b"

# MCP session variables
session = None
exit_stack = AsyncExitStack()


async def connect_to_server(server_script_path: str = "server.py"):
    """Connect to the MCP server using STDIO."""

    global session

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SCRIPT_DIR / server_script_path)],
    )

    # Launch and connect to MCP server
    stdio_transport = await exit_stack.enter_async_context(
        stdio_client(server_params)
    )

    read_stream, write_stream = stdio_transport

    session = await exit_stack.enter_async_context(
        ClientSession(read_stream, write_stream)
    )

    # Initialize MCP connection
    await session.initialize()

    # Discover available tools
    tools_result = await session.list_tools()

    print("\nConnected to MCP server!")
    print("Available tools:")

    for tool in tools_result.tools:
        print(f"  - {tool.name}: {tool.description}")


async def get_mcp_tools() -> List[Dict[str, Any]]:
    """Convert MCP tools into OpenAI-compatible function format."""

    tools_result = await session.list_tools()

    return [
        {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.inputSchema,
            },
        }
        for tool in tools_result.tools
    ]


async def process_query(query: str) -> str:
    """Process a user query using Qwen and MCP tools."""

    tools = await get_mcp_tools()

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful company policy assistant. "
                "When the user asks about company policies, "
                "use the get_knowledge_base tool to retrieve the information. "
                "Answer accurately using the retrieved knowledge base."
            )
        },
        {
            "role": "user",
            "content": query
        }
    ]

    # Send query and available tools to Qwen
    response = await openai_client.chat.completions.create(
        model=model,
        messages=messages,
        tools=tools,
        tool_choice="auto",
    )

    assistant_message = response.choices[0].message

    # Check whether Qwen requested a tool
    if assistant_message.tool_calls:

        # Preserve assistant tool-call message
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        # Execute requested MCP tools
        for tool_call in assistant_message.tool_calls:

            print(f"\nCalling MCP tool: {tool_call.function.name}")

            result = await session.call_tool(
                tool_call.function.name,
                arguments=json.loads(tool_call.function.arguments),
            )

            # Collect text returned by MCP
            tool_text = "\n".join(
                item.text
                for item in result.content
                if hasattr(item, "text")
            )

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_text,
            })

        # Send tool results back to Qwen
        final_response = await openai_client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tools,
            tool_choice="none",
        )

        return final_response.choices[0].message.content or ""

    # Return direct response if no tool was requested
    return assistant_message.content or ""


async def cleanup():
    """Close MCP and Ollama client connections."""

    try:
        await exit_stack.aclose()
    finally:
        await openai_client.close()


async def main():
    """Main execution."""

    try:
        await connect_to_server("server.py")

        query = "What is our company's vacation policy?"

        print(f"\nUser Query: {query}")

        response = await process_query(query)

        print("\nAI Response:")
        print(response)

    finally:
        await cleanup()


if __name__ == "__main__":
    asyncio.run(main())
