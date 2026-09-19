from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters


# MCP Toolset: mcp-server-fetch for real web content

fetch_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="uvx",
            args=["mcp-server-fetch", "--ignore-robots-txt"],
        ),
        timeout=30,
    ),
)

MODEL = "gemini-3.5-flash-lite"
