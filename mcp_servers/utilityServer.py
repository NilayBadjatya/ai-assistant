from datetime import datetime
from zoneinfo import ZoneInfo
from fastmcp import FastMCP

mcp = FastMCP("Utility Server")

@mcp.tool()
def get_current_time(country: str) -> str:
    """Returns the current time for a given time zone."""
    current_time = datetime.now(ZoneInfo(country))
    return current_time.strftime("%Y-%m-%d %H:%M:%S")

mcp.run(show_banner=False)