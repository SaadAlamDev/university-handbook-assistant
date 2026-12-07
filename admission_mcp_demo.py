"""Start the local MCP server and print the tool responses."""

import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters


async def main():
    server_script = Path(__file__).resolve().with_name("admission_mcp_server.py")
    server = StdioServerParameters(command=sys.executable, args=[str(server_script)])

    async with Client(server, read_timeout_seconds=10) as client:
        tools = await client.list_tools()
        print("Available tools:", ", ".join(tool.name for tool in tools.tools))

        for start_date, end_date in [
            ("2027-05-10", "2027-05-15"),
            ("2027-05-16", "2027-05-19"),
            ("2027-02-30", "2027-05-15"),
        ]:
            arguments = {"start_date": start_date, "end_date": end_date}
            print(f"\nfind_admission_events({arguments})")
            result = await client.call_tool("find_admission_events", arguments)
            print(result.model_dump_json(by_alias=True, exclude_none=True, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
