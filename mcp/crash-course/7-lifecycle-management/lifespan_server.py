
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from dataclasses import dataclass

from mcp.server.fastmcp import Context, FastMCP


# Application resource
@dataclass
class AppContext:
    message: str


# Initialize and clean up resources
@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[AppContext]:
    print("Starting MCP server: Initializing resources...")

    app_context = AppContext(
        message="MCP Lifespan Resource is Ready!"
    )

    try:
        yield app_context
    finally:
        print("Shutting down MCP server: Cleaning up resources...")


# Create MCP server with lifespan
mcp = FastMCP(
    "Lifecycle Management Demo",
    lifespan=app_lifespan
)


# Tool that accesses lifespan resources
@mcp.tool()
def get_status(ctx: Context) -> str:
    """Get the status of the application resource."""

    app_context = ctx.request_context.lifespan_context

    return app_context.message


if __name__ == "__main__":
    print("Starting Lifecycle Management MCP Server...")
    mcp.run(transport="stdio")
