import logging

from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

from app.config import get_settings

logger = logging.getLogger(__name__)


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


async def close_mcp_toolsets() -> None:
    """Cleanly close MCP toolset subprocesses on app shutdown."""
    try:
        await fetch_toolset.close()
    except Exception as exc:
        logger.debug("MCP fetch_toolset close skipped/failed: %s", exc)


MODEL = get_settings().gemini_model
if not MODEL:
    raise RuntimeError("GEMINI_MODEL is not set in environment.")
