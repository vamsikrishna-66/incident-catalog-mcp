"""Verify tool discovery and calls through the MCP stdio transport."""

import asyncio
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(
        command=sys.executable, args=[str(Path(__file__).with_name("server.py"))]
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            assert {tool.name for tool in tools.tools} == {
                "list_incidents", "get_incident", "summarize_incidents"
            }

            listed = await session.call_tool(
                "list_incidents", {"service": "CHECKOUT", "status": "resolved"}
            )
            assert not listed.isError
            assert listed.structuredContent["result"][0]["id"] == "INC-103"
            assert len(listed.structuredContent["result"]) == 1

            found = await session.call_tool("get_incident", {"incident_id": "INC-101"})
            assert not found.isError and found.structuredContent["id"] == "INC-101"

            summary = await session.call_tool("summarize_incidents", {"group_by": "service"})
            assert not summary.isError
            assert summary.structuredContent == {"billing": 1, "checkout": 2}

            unknown = await session.call_tool("get_incident", {"incident_id": "missing"})
            assert unknown.isError
            invalid = await session.call_tool("list_incidents", {"limit": 51})
            assert invalid.isError
    print("MCP smoke checks passed")


if __name__ == "__main__":
    asyncio.run(main())
