"""TicketPilot backend for Build with GraftCode (Track PS11).

Every public static method on TicketService is exposed by Graftcode Gateway
as an MCP tool. All methods return JSON strings because Graftcode does not
support dict/map return types. Docstrings are what the AI agent reads.
"""
import json
from datetime import datetime
from typing import Optional

VALID_STATUSES = ("open", "in_progress", "closed")
VALID_PRIORITIES = ("low", "medium", "high")
PRIORITY_RANK = {"high": 0, "medium": 1, "low": 2}

_tickets = {}
_state = {"next_id": 1}


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _json(data) -> str:
    return json.dumps(data, ensure_ascii=False)


def _error(message: str) -> str:
    return _json({"error": message})


class TicketService:
    """Support ticket manager with assignment, comments, search and stats."""

    @staticmethod
    def create_ticket(
        title: str,
        description: str,
        priority: str = "medium",
        assignee: Optional[str] = None,
    ) -> str:
        """Create a new ticket. Priority is low, medium or high. Assignee is optional. Returns the ticket as JSON."""
        title = (title or "").strip()
        if not title:
            return _error("Title is required")
        priority = (priority or "medium").lower()
        if priority not in VALID_PRIORITIES:
            return _error("Priority must be one of: " + ", ".join(VALID_PRIORITIES))

        ticket_id = _state["next_id"]
        _state["next_id"] += 1
        ticket = {
            "id": ticket_id,
            "title": title,
            "description": description,
            "priority": priority,
            "status": "open",
            "assignee": assignee,
            "comments": [],
            "created_at": _now(),
            "updated_at": _now(),
        }
        _tickets[ticket_id] = ticket
        return _json(ticket)

    @staticmethod
    def list_all_tickets() -> str:
        """List every ticket as a JSON array, most urgent first. Use this when no filters are needed."""
        return TicketService.list_tickets()

    @staticmethod
    def list_tickets(
        status: Optional[str] = None,
        priority: Optional[str] = None,
        assignee: Optional[str] = None,
    ) -> str:
        """List tickets matching optional filters as a JSON array, most urgent first. Use only when filtering. Pass an empty string for any filter you do not need."""
        results = list(_tickets.values())
        status_clean = (status or "").strip().lower()
        priority_clean = (priority or "").strip().lower()
        assignee_clean = (assignee or "").strip().lower()
        if status_clean:
            results = [t for t in results if t["status"] == status_clean]
        if priority_clean:
            results = [t for t in results if t["priority"] == priority_clean]
        if assignee_clean:
            results = [
                t for t in results
                if (t["assignee"] or "").lower() == assignee_clean
            ]
        results.sort(key=lambda t: (PRIORITY_RANK[t["priority"]], t["id"]))
        return _json(results)

    @staticmethod
    def get_ticket(ticket_id: int) -> str:
        """Get the full details of one ticket, including comments, as JSON."""
        ticket = _tickets.get(ticket_id)
        return _json(ticket) if ticket else _error("Ticket not found")

    @staticmethod
    def search_tickets(keyword: str) -> str:
        """Find tickets whose title or description contains the keyword. Returns a JSON array."""
        kw = (keyword or "").strip().lower()
        if not kw:
            return _json([])
        found = [
            t for t in _tickets.values()
            if kw in t["title"].lower() or kw in (t["description"] or "").lower()
        ]
        return _json(found)

    @staticmethod
    def update_status(ticket_id: int, status: str) -> str:
        """Change a ticket's status to open, in_progress or closed. Returns the updated ticket as JSON."""
        ticket = _tickets.get(ticket_id)
        if not ticket:
            return _error("Ticket not found")
        status = (status or "").lower()
        if status not in VALID_STATUSES:
            return _error("Status must be one of: " + ", ".join(VALID_STATUSES))
        ticket["status"] = status
        ticket["updated_at"] = _now()
        return _json(ticket)

    @staticmethod
    def update_priority(ticket_id: int, priority: str) -> str:
        """Change a ticket's priority to low, medium or high. Returns the updated ticket as JSON."""
        ticket = _tickets.get(ticket_id)
        if not ticket:
            return _error("Ticket not found")
        priority = (priority or "").lower()
        if priority not in VALID_PRIORITIES:
            return _error("Priority must be one of: " + ", ".join(VALID_PRIORITIES))
        ticket["priority"] = priority
        ticket["updated_at"] = _now()
        return _json(ticket)

    @staticmethod
    def assign_ticket(ticket_id: int, assignee: str) -> str:
        """Assign a ticket to a person by name. Returns the updated ticket as JSON."""
        ticket = _tickets.get(ticket_id)
        if not ticket:
            return _error("Ticket not found")
        if not (assignee or "").strip():
            return _error("Assignee name is required")
        ticket["assignee"] = assignee.strip()
        ticket["updated_at"] = _now()
        return _json(ticket)

    @staticmethod
    def add_comment(ticket_id: int, author: str, text: str) -> str:
        """Add a comment to a ticket. Returns the updated ticket as JSON."""
        ticket = _tickets.get(ticket_id)
        if not ticket:
            return _error("Ticket not found")
        if not (text or "").strip():
            return _error("Comment text is required")
        ticket["comments"].append(
            {"author": author or "anonymous", "text": text.strip(), "at": _now()}
        )
        ticket["updated_at"] = _now()
        return _json(ticket)

    @staticmethod
    def delete_ticket(ticket_id: int) -> str:
        """Permanently delete a ticket. Returns a JSON confirmation."""
        if ticket_id not in _tickets:
            return _error("Ticket not found")
        del _tickets[ticket_id]
        return _json({"deleted": ticket_id})

    @staticmethod
    def summarize() -> str:
        """Return JSON with totals by status, priority and assignee, plus open high-priority tickets."""
        by_status, by_priority, by_assignee, urgent = {}, {}, {}, []
        for t in _tickets.values():
            by_status[t["status"]] = by_status.get(t["status"], 0) + 1
            by_priority[t["priority"]] = by_priority.get(t["priority"], 0) + 1
            who = t["assignee"] or "unassigned"
            by_assignee[who] = by_assignee.get(who, 0) + 1
            if t["priority"] == "high" and t["status"] != "closed":
                urgent.append({"id": t["id"], "title": t["title"], "status": t["status"]})
        return _json({
            "total": len(_tickets),
            "by_status": by_status,
            "by_priority": by_priority,
            "by_assignee": by_assignee,
            "urgent_open": urgent,
        })

    @staticmethod
    def load_demo_data() -> str:
        """Add a few sample tickets so the agent has something to work with. Returns a JSON confirmation."""
        samples = [
            ("Login page crashes on mobile", "App closes after tapping Sign in", "high", "Riya"),
            ("Invoice PDF has wrong total", "Tax is counted twice", "medium", "Aman"),
            ("Add dark mode", "Requested by several users", "low", None),
        ]
        for title, desc, prio, who in samples:
            TicketService.create_ticket(title, desc, prio, who)
        return _json({"added": len(samples), "total": len(_tickets)})
