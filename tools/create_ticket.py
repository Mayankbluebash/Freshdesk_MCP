"""
Tool to create a new Freshdesk ticket with numeric priority (1–4).
"""

from typing import List, Dict
from mcp.types import TextContent
from mcp_servers.freshdesk.ticket_validator import TicketValidator
from mcp_servers.freshdesk.utils import post
import asyncio

validator = TicketValidator()


def create_ticket(
    requester_email: str,
    subject: str,
    description: str,
    priority: int
) -> Dict:
    """Create a new ticket in Freshdesk (priority is numeric 1–4)."""
    
    # Ensure priority is numeric and valid
    if not isinstance(priority, int) or priority not in [1, 2, 3, 4]:
        return {
            "success": False,
            "error": "Invalid priority",
            "details": ["Priority must be an integer (1=Low, 2=Medium, 3=High, 4=Urgent)"]
        }

    # Validate ticket content
    is_valid, errors = validator.validate_create(subject, description, priority)
    if not is_valid:
        return {"success": False, "error": "Validation failed", "details": errors}

    # Freshdesk ticket payload
    payload = {
        "email": requester_email,
        "subject": subject,
        "description": description,
        "priority": priority,
        "status": 2,  # Open
    }

    try:
        response = post("/api/v2/tickets", payload)
    except Exception as e:
        return {"success": False, "error": "API call failed", "details": [str(e)]}

    if isinstance(response, dict) and response.get("id"):
        return {
            "success": True,
            "message": "Ticket created successfully",
            "data": {
                "id": response["id"],
                "subject": response["subject"],
                "status": response["status"],
                "priority": response.get("priority"),  # numeric value
            },
        }

    return {"success": False, "error": "Failed to create ticket", "details": [str(response)]}


async def create_ticket_tool(
    requester_email: str,
    subject: str,
    description: str,
    priority: int
) -> List[TextContent]:
    """Async MCP-compatible wrapper for create_ticket()."""
    
    result = await asyncio.to_thread(create_ticket, requester_email, subject, description, priority)

    if result.get("success"):
        ticket = result["data"]
        msg = (
            f"✅ {result['message']}\n"
            f"Ticket ID: {ticket['id']}\n"
            f"Subject: {ticket['subject']}\n"
            f"Status: {ticket['status']}\n"
            f"Priority (numeric): {ticket.get('priority', 'N/A')}"
        )
    else:
        msg = f"❌ {result['error']}\n"
        if "details" in result:
            msg += "\n" + "\n".join(result["details"])

    return [TextContent(type="text", text=msg)]
