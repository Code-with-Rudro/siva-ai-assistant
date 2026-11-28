
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    # Locate the MCP server file
    server_file = Path(__file__).parent / "mcp_server.py"

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(server_file)]
    )

    # Connect to MCP server
    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            # Initialize connection
            await session.initialize()
            print("MCP connection initialized!")

            # Discover available tools
            tools = await session.list_tools()

            print("\nAvailable MCP Tools:")

            for tool in tools.tools:
                print(f"- {tool.name}: {tool.description}")

            # Test calculator
            print("\nTesting Calculator:")

            result = await session.call_tool(
                "calculator",
                arguments={
                    "a": 250,
                    "b": 45,
                    "operation": "multiply"
                }
            )

            print("250 × 45 =", result.content[0].text)

            # Test current time
            print("\nTesting Current Time:")

            result = await session.call_tool(
                "get_current_time",
                arguments={}
            )

            print(result.content[0].text)

            # Test note saving
            print("\nTesting Note Saving:")

            result = await session.call_tool(
                "save_note",
                arguments={
                    "note": "My first note saved through an MCP tool."
                }
            )

            print(result.content[0].text)

            # Test persistent memory saving
            print("\nTesting Persistent Memory Saving:")

            result = await session.call_tool(
                "remember_information",
                arguments={
                    "text": "Rudro is learning Agentic AI and prefers Python programming."
                }
            )

            print(result.content[0].text)

            # Test persistent memory retrieval
            print("\nTesting Persistent Memory Retrieval:")

            result = await session.call_tool(
                "recall_information",
                arguments={
                    "query": "Which programming language does Rudro prefer?"
                }
            )

            print(result.content[0].text)

            print("\nAll MCP tool tests completed!")


if __name__ == "__main__":
    asyncio.run(main())
