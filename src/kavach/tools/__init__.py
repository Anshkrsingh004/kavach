"""Investigation tools and the uniform contract they share."""

from kavach.tools.base import ToolResult, kavach_tool
from kavach.tools.registry import available_tools, dispatch, get_tool

__all__ = ["ToolResult", "available_tools", "dispatch", "get_tool", "kavach_tool"]
