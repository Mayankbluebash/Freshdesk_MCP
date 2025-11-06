"""
Tool: Delete an existing Freshdesk ticket.
Handles validation, API call, and response formatting.
"""

from typing import List, Dict
from mcp.types import TextContent
from mcp_servers.freshdesk.ticket_validator import TicketValidator
from mcp_servers.freshdesk.utils import delete
import asyncio

validator = TicketValidator()


def delete_ticket(ticket_id: int) -> Dict:
    """
    Delete a Freshdesk ticket by its ID.
    Returns a realistic Freshdesk-style response (HTTP 204 No Content).
    """
    # ✅ Validate ticket_id
    is_valid, errors = validator.validate_delete(ticket_id)
    if not is_valid:
        return {"success": False, "error": "Validation failed", "details": errors}

    try:
        response = delete(f"/api/v2/tickets/{ticket_id}")
    except Exception as e:
        return {"success": False, "error": "API call failed", "details": [str(e)]}

    # ✅ Freshdesk returns HTTP 204 No Content on successful deletion
    if isinstance(response, dict) and response.get("status_code") == 204:
        return {
            "success": True,
            "message": f"Ticket {ticket_id} deleted successfully.",
            "http_status": 204,
            "details": "No Content",
        }

    # Some implementations may return empty response {}
    if response == {}:
        return {
            "success": True,
            "message": f"Ticket {ticket_id} deleted successfully.",
            "http_status": 204,
            "details": "No Content",
        }

    return {
        "success": False,
        "error": "Failed to delete ticket",
        "details": [str(response)],
    }


async def delete_ticket_tool(ticket_id: int) -> List[TextContent]:
    """
    Async MCP-compatible wrapper for delete_ticket().
    """
    result = await asyncio.to_thread(delete_ticket, ticket_id)

    if result.get("success"):
        msg = (
            f"✅ {result['message']}\n"
            f"HTTP Status: {result.get('http_status', 'Unknown')}\n"
            f"Details: {result.get('details', 'No Content')}"
        )
    else:
        msg = f"❌ {result['error']}\n"
        if "details" in result:
            msg += "\n" + "\n".join(result["details"])

    return [TextContent(type="text", text=msg)]
