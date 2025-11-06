"""
Tool to fetch Freshdesk tickets filtered by requester email (if provided).
"""

from typing import Optional, List
from urllib.parse import quote
from mcp.types import TextContent
from mcp_servers.freshdesk.utils import get


async def get_ticket(requester_email: Optional[str] = None) -> List[TextContent]:
    """
    Internal function to fetch tickets from Freshdesk.
    Optionally filter by requester email.
    """
    try:
        if requester_email:
            # First try direct ticket list with email filter
            endpoint = f"/api/v2/tickets?email={quote(requester_email)}&per_page=100"
            response = get(endpoint)
            
            # If no results, try search endpoint
            if not response or (isinstance(response, list) and not response):
                query = f'email:\"{quote(requester_email)}\"'
                endpoint = f"/api/v2/search/tickets?query={quote(query)}"
                response = get(endpoint)
        else:
            # Fetch all tickets (default)
            endpoint = "/api/v2/tickets?per_page=100"
            response = get(endpoint)
            
        # Debug response
        if isinstance(response, dict) and "error" in response:
            error_details = (
                f"Status: {response.get('status_code')}\n"
                f"Error: {response.get('error')}\n"
                f"Details: {response.get('details')}\n"
                f"URL: {response.get('url')}"
            )
            return [TextContent(type="text", text=f"❌ API Error:\n{error_details}")]

        # Handle errors
        if not response:
            msg = "ℹ️ No response from Freshdesk API."
        elif isinstance(response, dict) and "errors" in response:
            msg = f"❌ ERROR: Failed to fetch tickets\n{response['errors']}"
        else:
            # Handle both list (normal API) and dict (search API) shapes
            if isinstance(response, dict):
                tickets = response.get("results", [])
            elif isinstance(response, list):
                tickets = response
            else:
                msg = f"❌ Unexpected response type: {type(response)}"
                return [TextContent(type="text", text=msg)]

            if not tickets:
                msg = "ℹ️ No tickets found in Freshdesk."
            else:
                msg_lines = [f"✅ SUCCESS: Found {len(tickets)} tickets", ""]
                for t in tickets[:100]:
                    msg_lines.append(
                        f"ID: {t.get('id')}, "
                        f"Subject: {t.get('subject', 'No subject')}, "
                        f"Status: {t.get('status')}, "
                        f"Priority: {t.get('priority', 'N/A')}"
                    )
                msg = "\n".join(msg_lines)

    except Exception as e:
        msg = f"❌ ERROR: Exception while fetching tickets\n{str(e)}"

    return [TextContent(type="text", text=msg)]


# 👇 MCP Tool entrypoint
async def get_tickets_tool(requester_email: Optional[str] = None) -> List[TextContent]:
    """
    MCP tool entrypoint to fetch Freshdesk tickets.
    Use requester_email to filter results if needed.
    """
    return await get_ticket(requester_email)
