"""
Tool to update an existing Freshdesk ticket, returning a realistic Freshdesk-style JSON response.
Preserves existing priority and status values unless explicitly changed.
"""

from typing import Optional, List, Dict
from mcp.types import TextContent
from mcp_servers.freshdesk.ticket_validator import TicketValidator
from mcp_servers.freshdesk.utils import put, get


# Initialize validator
validator = TicketValidator()


def update_ticket(
    ticket_id: int,
    status: Optional[int] = None,
    priority: Optional[int] = None,
    subject: Optional[str] = "",
    description: Optional[str] = None,
    comment: Optional[str] = None,
    responder_id: Optional[int] = None,
) -> dict:
    """Update an existing Freshdesk ticket with stable priority behavior."""

    # 🧩 Validate ticket_id
    if not isinstance(ticket_id, int) or ticket_id <= 0:
        return {"success": False, "error": f"Invalid ticket_id: {ticket_id}"}

    print(f"🧩 [update_ticket] Updating Freshdesk ticket ID: {ticket_id}")

    # ✅ Fetch current ticket to preserve existing fields
    try:
        existing_ticket = get(f"/api/v2/tickets/{ticket_id}")
        if not isinstance(existing_ticket, dict) or "id" not in existing_ticket:
            return {"success": False, "error": "Ticket not found or invalid response."}
    except Exception as e:
        return {"success": False, "error": f"Failed to fetch ticket {ticket_id}", "details": [str(e)]}

    # Preserve current values unless overridden
    current_status = existing_ticket.get("status", 3)
    current_priority = existing_ticket.get("priority", 2)
    current_subject = existing_ticket.get("subject", "")
    current_description = existing_ticket.get("description", "<div>Not given.</div>")

    # Apply new values only if provided
    final_status = status if status is not None else current_status
    final_priority = priority if priority is not None else current_priority
    final_subject = subject if subject else current_subject
    final_description = description if description else current_description

    # 🧩 Enforce Freshdesk-accepted values
    valid_priorities = [1, 2, 3, 4]
    valid_statuses = [2, 3, 4, 5, 6, 7, 8]
    if final_priority not in valid_priorities:
        final_priority = current_priority
    if final_status not in valid_statuses:
        final_status = current_status

    payload = {
        "status": final_status,
        "priority": final_priority,
        "subject": final_subject,
        "description": final_description,
    }
    if responder_id is not None:
        payload["responder_id"] = responder_id

    print(f"🧩 [update_ticket] Final payload: {payload}")

    # ✅ Update the ticket
    response = put(f"/api/v2/tickets/{ticket_id}", payload)
    print(f"🧩 [update_ticket] PUT response: {response}")

    if isinstance(response, dict) and response.get("id"):
        ticket = response
        formatted_response = {
            "cc_emails": ticket.get("cc_emails", []),
            "fwd_emails": ticket.get("fwd_emails", []),
            "reply_cc_emails": ticket.get("reply_cc_emails", []),
            "description_text": ticket.get("description_text", final_description),
            "description": ticket.get("description", final_description),
            "spam": ticket.get("spam", False),
            "email_config_id": ticket.get("email_config_id"),
            "fr_escalated": ticket.get("fr_escalated", False),
            "group_id": ticket.get("group_id"),
            "priority": ticket.get("priority", final_priority),
            "requester_id": ticket.get("requester_id", 1),
            "responder_id": ticket.get("responder_id", responder_id),
            "source": ticket.get("source", 3),
            "status": ticket.get("status", final_status),
            "subject": ticket.get("subject", final_subject),
            "id": ticket.get("id", ticket_id),
            "type": ticket.get("type"),
            "to_emails": ticket.get("to_emails"),
            "product_id": ticket.get("product_id"),
            "attachments": ticket.get("attachments", []),
            "is_escalated": ticket.get("is_escalated", False),
            "tags": ticket.get("tags", []),
            "created_at": ticket.get("created_at"),
            "updated_at": ticket.get("updated_at"),
            "due_by": ticket.get("due_by"),
            "fr_due_by": ticket.get("fr_due_by"),
        }

        return {"success": True, "message": "Ticket updated successfully", "data": formatted_response}

    return {"success": False, "error": "Failed to update ticket", "details": [str(response)]}


# ✅ Async MCP-compatible wrapper
async def update_ticket_tool(
    ticket_id: int,
    status: Optional[int] = None,
    priority: Optional[int] = None,
    subject: Optional[str] = "",
    description: Optional[str] = None,
    comment: Optional[str] = None,
    responder_id: Optional[int] = None,
) -> List[TextContent]:
    print(f"🧩 [update_ticket_tool] Incoming ticket_id: {ticket_id}")
    result = update_ticket(ticket_id, status, priority, subject, description, comment, responder_id)

    if result.get("success"):
        ticket = result["data"]
        msg = (
            f"✅ {result['message']}\n"
            f"Ticket ID: {ticket['id']}\n"
            f"Subject: {ticket['subject']}\n"
            f"Status: {ticket['status']}\n"
            f"Priority: {ticket['priority']}"
        )
    else:
        msg = f"❌ {result['error']}\n"
        if "details" in result:
            msg += "\n" + "\n".join(result["details"])
    return [TextContent(type="text", text=msg)]
