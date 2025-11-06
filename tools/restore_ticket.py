"""
Tool: Restore a deleted Freshdesk ticket.
Uses PUT /api/v2/tickets/[id]/restore
Returns a realistic Freshdesk-style HTTP 204 No Content response.
"""

from typing import List, Dict
from mcp.types import TextContent
from mcp_servers.freshdesk.ticket_validator import TicketValidator
from mcp_servers.freshdesk.utils import put
import asyncio

# Initialize validator
validator = TicketValidator()


def restore_ticket(ticket_id: int) -> Dict:
    """
    Restore a deleted Freshdesk ticket by its ID.
    """
    # ✅ Validate ticket ID
    is_valid, errors = validator.validate_delete(ticket_id)
    if not is_valid:
        return {"success": False, "error": "Validation failed", "details": errors}

    try:
        # ✅ Call Freshdesk restore API
        response = put(f"/api/v2/tickets/{ticket_id}/restore", payload={})
    except Exception as e:
        return {"success": False, "error": "API call failed", "details": [str(e)]}

    # ✅ Freshdesk returns HTTP 204 No Content on success
    if isinstance(response, dict) and response.get("status_code") == 204:
        return {
            "success": True,
            "message": f"Ticket {ticket_id} restored successfully.",
            "http_status": 204,
            "details": "No Content",
        }

    # Handle empty {} response (Freshdesk sometimes does this)
    if response == {}:
        return {
            "success": True,
            "message": f"Ticket {ticket_id} restored successfully.",
            "http_status": 204,
            "details": "No Content",
        }

    return {
        "success": False,
        "error": "Failed to restore ticket",
        "details": [str(response)],
    }


# ✅ Async MCP-compatible wrapper
async def restore_ticket_tool(ticket_id: int) -> List[TextContent]:
    """
    Async MCP-compatible wrapper for restore_ticket().
    """
    result = await asyncio.to_thread(restore_ticket, ticket_id)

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
