import sys
import requests
from fastmcp import FastMCP

mcp = FastMCP("Weather Server")

@mcp.tool()
def get_weather(city):
    """Fetches the current weather for a given city."""
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    print(f"\n{city} weather response:", response, file=sys.stderr)
    return response.text.strip()

mcp.run(show_banner=False)