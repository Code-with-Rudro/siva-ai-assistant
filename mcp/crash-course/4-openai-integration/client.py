
import asyncio
import json
import sys
from pathlib import Path
from contextlib import AsyncExitStack
from typing import Any, Dict, List, Optional

import nest_asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AsyncOpenAI

# Project directory
SCRIPT_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()

nest_asyncio.apply()


class MCPOpenAIClient:
    """Client for interacting with Ollama models using MCP tools."""

    def __init__(self, model: str = "qwen2.5:7b"):
        """Initialize the Ollama MCP client."""

        self.session: Optional[ClientSession] = None
        self.exit_stack = AsyncExitStack()

        # Connect to local Ollama
        self.openai_client = AsyncOpenAI(
            base_url="http://localhost:11434/v1",
            api_key="ollama"
        )

        self.model = model
        self.stdio: Optional[Any] = None
        self.write: Optional[Any] = None

    async def connect_to_server(self, server_script_path: str = "server.py"):
        """Connect to the MCP server using STDIO."""

        server_params = StdioServerParameters(
            command=sys.executable,
            args=[str(SCRIPT_DIR / server_script_path)],
        )

        # Establish MCP connection
        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )

        self.stdio, self.write = stdio_transport

        self.session = await self.exit_stack.enter_async_context(
            ClientSession(self.stdio, self.write)
        )

        # Initialize MCP session
        await self.session.initialize()

        # Discover available tools
        tools_result = await self.session.list_tools()

        print("\nConnected to MCP server!")
        print("Available tools:")

        for tool in tools_result.tools:
            print(f"  - {tool.name}: {tool.description}")

    async def get_mcp_tools(self) -> List[Dict[str, Any]]:
        """Convert MCP tools into OpenAI-compatible format."""

        tools_result = await self.session.list_tools()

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

    async def process_query(self, query: str) -> str:
        """Process a user query using Ollama and MCP tools."""

        tools = await self.get_mcp_tools()

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a helpful company policy assistant. "
                    "When the user asks about company policies, "
                    "use the get_knowledge_base tool to retrieve information. "
                    "Answer accurately using the retrieved knowledge base."
                )
            },
            {
                "role": "user",
                "content": query
            }
        ]

        # Initial AI request
        response = await self.openai_client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )

        assistant_message = response.choices[0].message

        # Handle tool calls
        if assistant_message.tool_calls:

            # Add assistant tool-call message to conversation
            messages.append(
                assistant_message.model_dump(exclude_none=True)
            )

            for tool_call in assistant_message.tool_calls:

                print(f"\nCalling MCP tool: {tool_call.function.name}")

                # Execute the requested MCP tool
                result = await self.session.call_tool(
                    tool_call.function.name,
                    arguments=json.loads(tool_call.function.arguments),
                )

                # Extract tool response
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

            # Send tool results back to Ollama
            final_response = await self.openai_client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=tools,
                tool_choice="none",
            )

            return final_response.choices[0].message.content or ""

        # Return direct response if no tool call was made
        return assistant_message.content or ""

    async def cleanup(self):
        """Clean up MCP and Ollama connections."""

        try:
            await self.exit_stack.aclose()
        finally:
            await self.openai_client.close()


async def main():
    """Main entry point."""

    client = MCPOpenAIClient()

    try:
        await client.connect_to_server("server.py")

        query = "What is our company's vacation policy?"

        print(f"\nUser Query: {query}")

        response = await client.process_query(query)

        print("\nAI Response:")
        print(response)

    finally:
        await client.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
