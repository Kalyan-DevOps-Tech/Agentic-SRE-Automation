"""Launch from the repository root with python -m mcp_copilot.server."""
from mcp.server.fastmcp import FastMCP
from .core import triage

server = FastMCP("sre-slo-copilot")
server.tool()(triage)

if __name__ == "__main__":
    server.run(transport="stdio")
