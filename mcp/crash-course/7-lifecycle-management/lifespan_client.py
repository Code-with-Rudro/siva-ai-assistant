
import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    server_params = StdioServerParameters(
        command="python",
        args=["lifespan_server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            # Phase 1: Initialization
            await session.initialize()
            print("Client initialized successfully!")

            # Phase 2: Operation
            tools = await session.list_tools()
            print("\nAvailable tools:")

            for tool in tools.tools:
                print(f"- {tool.name}: {tool.description}")

            result = await session.call_tool(
                "get_status",
                arguments={}
            )

            print("\nTool result:")
            print(result.content[0].text)

            # Phase 3: Termination
            print("\nClosing MCP client session...")


if __name__ == "__main__":
    asyncio.run(main())
