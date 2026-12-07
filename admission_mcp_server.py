"""Expose the fictional admissions calendar over local MCP stdio."""

from typing import TypedDict

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

import admission_events


server = MCPServer("Sample admissions calendar")


class CalendarResult(TypedDict):
    sample_calendar: bool
    events: list[dict[str, str]]


@server.tool(annotations=ToolAnnotations(read_only_hint=True))
def find_admission_events(start_date: str, end_date: str) -> CalendarResult:
    """Read fictional admissions events between two YYYY-MM-DD dates, inclusive."""
    try:
        events = admission_events.find_admission_events(start_date, end_date)
    except ValueError as error:
        raise ToolError(str(error)) from error
    return {"sample_calendar": True, "events": events}


if __name__ == "__main__":
    server.run(transport="stdio")
