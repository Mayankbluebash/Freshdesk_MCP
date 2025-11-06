"""
Module for validating Freshdesk tickets.
Contains functions to check ticket data and enforce rules.
"""


class TicketValidator:
    """
    This module validates Freshdesk ticket fields like subject, description, priority, and status.
    """

    VALID_PRIORITIES_TEXT = ["low", "medium", "high", "urgent"]
    VALID_PRIORITIES_NUM = [1, 2, 3, 4]
    VALID_STATUSES = ["open", "pending", "resolved", "closed"]

    PRIORITY_MAP = {
        "low": 1,
        "medium": 2,
        "high": 3,
        "urgent": 4,
    }

    @staticmethod
    def validate_subject(subject: str) -> tuple[bool, str]:
        """Validate the subject of a Freshdesk ticket."""
        if not subject or len(subject.strip()) < 5:
            return False, "✗ That’s too vague — describe your issue properly!"
        if len(subject.strip()) > 150:
            return False, "✗ Whoa there, Shakespeare. Keep it under 150 characters."
        return True, "✓ Subject looks good!"

    @staticmethod
    def validate_description(description: str) -> tuple[bool, str]:
        """Validate the description of a Freshdesk ticket."""
        if not description or len(description.strip()) < 10:
            return False, "✗ Need more details — we can’t read minds yet!"
        return True, "✓ Description approved."

    @staticmethod
    def validate_priority(priority) -> tuple[bool, str]:
        """Validate the priority of a Freshdesk ticket (accepts int or text)."""
        # Handle string priorities (e.g., "high")
        if isinstance(priority, str):
            priority_lower = priority.lower().strip()
            if priority_lower not in TicketValidator.VALID_PRIORITIES_TEXT:
                return (
                    False,
                    f"✗ Invalid priority. Please choose one of {TicketValidator.VALID_PRIORITIES_TEXT} "
                    f"or use numbers 1–4."
                )
            # Convert valid string to numeric internally
            numeric_value = TicketValidator.PRIORITY_MAP[priority_lower]
            return True, f"✓ Priority accepted (mapped to {numeric_value})."

        # Handle numeric priorities
        elif isinstance(priority, int):
            if priority not in TicketValidator.VALID_PRIORITIES_NUM:
                return (
                    False,
                    f"✗ Invalid numeric priority. Must be one of {TicketValidator.VALID_PRIORITIES_NUM}."
                )
            return True, "✓ Numeric priority accepted."

        # Invalid type
        else:
            return (
                False,
                "✗ Invalid type for priority — must be a string or an integer (1–4)."
            )

    @staticmethod
    def validate_ticket_id(ticket_id: int) -> tuple[bool, str]:
        """Validate the ticket ID."""
        if not isinstance(ticket_id, int) or ticket_id <= 0:
            return False, "✗ That’s not a valid ticket ID — try again!"
        return True, "✓ Ticket ID is valid."

    @staticmethod
    def validate_status(status: str) -> tuple[bool, str]:
        """Validate the status of a Freshdesk ticket."""
        if status.lower() not in TicketValidator.VALID_STATUSES:
            return (
                False,
                f"✗ Invalid status. Stick to {TicketValidator.VALID_STATUSES}.",
            )
        return True, "✓ Status looks good."

    @staticmethod
    def validate_create(
        subject: str, description: str, priority
    ) -> tuple[bool, list[str]]:
        """Validate inputs for creating a Freshdesk ticket."""
        errors = []
        for valid, msg in [
            TicketValidator.validate_subject(subject),
            TicketValidator.validate_description(description),
            TicketValidator.validate_priority(priority),
        ]:
            if not valid:
                errors.append(msg)
        return (len(errors) == 0, errors)

    @staticmethod
    def validate_update(
        ticket_id: int, status: str, comment: str
    ) -> tuple[bool, list[str]]:
        """Validate inputs for updating a Freshdesk ticket."""
        errors = []
        for valid, msg in [
            TicketValidator.validate_ticket_id(ticket_id),
            TicketValidator.validate_status(status),
        ]:
            if not valid:
                errors.append(msg)

        if comment and len(comment.strip()) < 3:
            errors.append("✗ Comment too short — give at least a sentence of detail!")

        return (len(errors) == 0, errors)

    @staticmethod
    def validate_delete(ticket_id: int) -> tuple[bool, list[str]]:
        """Validate inputs for deleting a Freshdesk ticket."""
        valid, msg = TicketValidator.validate_ticket_id(ticket_id)
        if not valid:
            return (False, [msg])
        return (True, [])
