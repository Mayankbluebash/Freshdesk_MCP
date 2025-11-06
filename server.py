"""
This module runs the FastMCP server for Freshdesk.
It handles API requests and serves responses using tools for ticket management.
"""

import os
import sys
import socket

# Add the project root to Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, project_root)

from fastmcp import FastMCP
from mcp_servers.freshdesk.tools.create_ticket import create_ticket_tool as create_event  # ✅ renamed from create_ticket
from mcp_servers.freshdesk.tools.update_ticket import update_ticket_tool
from mcp_servers.freshdesk.tools.delete_ticket import delete_ticket_tool
from mcp_servers.freshdesk.tools.restore_ticket import restore_ticket_tool
from mcp_servers.freshdesk.tools.get_ticket import get_tickets_tool

# Optional: if you add restore functionality later
# from tools.restore_ticket import restore_ticket_tool

# Initialize FastMCP app for Freshdesk
app = FastMCP("freshdesk-server")

# Register tools
app.tool(description="Create a new Freshdesk ticket")(create_event)
app.tool(description="Update an existing Freshdesk ticket")(update_ticket_tool)
app.tool(description="Delete a Freshdesk ticket")(delete_ticket_tool)
app.tool(description="Restore a deleted Freshdesk ticket")(restore_ticket_tool)
app.tool(description="Get Freshdesk tickets by requester email")(get_tickets_tool)
# app.tool(description="Restore a deleted Freshdesk ticket")(restore_ticket_tool)

def _find_free_port(host: str, start_port: int = 8000, max_tries: int = 100) -> int:
    """Return a free TCP port starting at start_port (inclusive).

    Tries sequential ports up to start_port + max_tries. Raises RuntimeError if none free.
    """
    for port in range(start_port, start_port + max_tries + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            # On Windows SO_REUSEADDR has different behavior, do not set it here.
            try:
                s.bind((host, port))
                # bind succeeded, port is free
                return port
            except OSError:
                continue
    raise RuntimeError(f"No free port found in range {start_port}-{start_port+max_tries}")


# Run server
if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")
    try:
        default_port = int(os.getenv("PORT", "8000"))
    except Exception:
        default_port = 8000

    try:
        port = _find_free_port(host, start_port=default_port, max_tries=200)
        if port != default_port:
            print(f"⚠️  Port {default_port} is in use — using {port} instead.")
        print(f"🚀 FastMCP Freshdesk Server starting at http://{host}:{port}/mcp")
        app.run(
            transport="http",
            host=host,
            port=port,
            path="/mcp",
        )
    except RuntimeError as e:
        print(f"ERROR: {e}")
        print("Server not started. Please free a port or set PORT to an unused port.")
