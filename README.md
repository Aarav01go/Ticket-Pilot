# TicketPilot

Track: PS11 (AI Agents & MCP), Build with GraftCode hackathon

TicketPilot is an AI-managed support ticket service backed by a plain Python class (`TicketService`). Graftcode Gateway (`./gg`) inspects the module and exposes all **12** public static methods automatically as MCP tools so an AI agent can manage tickets in plain English.

## How Graftcode is used here

There is no Flask or FastAPI, no HTTP routes, no custom MCP server code, and no hand-written tool schemas. The backend is only plain Python static methods in `TicketService`. Graftcode Gateway (`gg`) reads those methods, generates the `/mcp` endpoint automatically, and Graftcode Vision displays all 12 tools at `http://localhost:8080`.

## Architecture

```text
+----------+       MCP (/mcp)       +------------------------+       Python       +-----------------------+
| AI agent | ---------------------> | Graftcode Gateway (gg) | -----------------> | TicketService (Python)|
+----------+   Streamable HTTP      +------------------------+   Static Methods   +-----------------------+
                                               |
                                               v
                                    Vision UI (localhost:8080)
```

## Available MCP Tools (12)

1. `create_ticket(title, description, priority="medium", assignee=None)` — Create a new ticket with priority (`low`, `medium`, `high`) and optional assignee; returns JSON.
2. `list_all_tickets()` — List every ticket as a JSON array, most urgent first (use when no filters are needed).
3. `list_tickets(status=None, priority=None, assignee=None)` — List tickets matching optional filters, most urgent first; pass `""` for any unused filter.
4. `get_ticket(ticket_id)` — Get full details of one ticket, including comments, as JSON.
5. `search_tickets(keyword)` — Find tickets whose title or description contains the keyword; returns a JSON array.
6. `update_status(ticket_id, status)` — Change a ticket's status to `open`, `in_progress`, or `closed`.
7. `update_priority(ticket_id, priority)` — Change a ticket's priority to `low`, `medium`, or `high`.
8. `assign_ticket(ticket_id, assignee)` — Assign a ticket to a person by name.
9. `add_comment(ticket_id, author, text)` — Add a timestamped comment to a ticket.
10. `delete_ticket(ticket_id)` — Permanently delete a ticket and return a JSON confirmation.
11. `summarize()` — Return JSON totals by status, priority, and assignee, plus open high-priority tickets.
12. `load_demo_data()` — Seed 3 sample tickets so the agent has initial data to work with.

## Setup

1. Clone the repository and enter the project directory:
   ```bash
   git clone https://github.com/Aarav01go/Ticket-Pilot.git
   cd Ticket-Pilot
   ```
2. Sign up at [portal.graftcode.com](https://portal.graftcode.com), create a project, and generate a project key.
3. Copy `.env.example` to `.env` and add your key to `GC_PROJECT_KEY`:
   ```bash
   cp .env.example .env
   ```
4. Install Graftcode Gateway (`gg`) in this directory:
   ```bash
   curl -fsSL https://grft.dev/get | sh
   ```
   Choose **option 2** when prompted.
5. Install Python development headers (and ensure Python 3.13 is installed):
   - Fedora / RHEL: `sudo dnf install python3-devel`
   - Debian / Ubuntu: `sudo apt-get install libpython3-dev`
6. Start the gateway (automatically sets up `~/py313` for Python 3.13, stops any old instance, runs on ports `8080` and `8081` with `--GV`, and logs to `gg.log`):
   ```bash
   ./start.sh
   ```
7. Open Graftcode Vision at `http://localhost:8080`.

## Connect your agent

Connect Antigravity CLI (`agy`) to the Streamable HTTP MCP endpoint:

```bash
agy mcp add --type http ticketpilot http://localhost:8080/mcp
```

Note: Claude Code uses:

```bash
claude mcp add --transport http ticketpilot http://localhost:8080/mcp
```

Restart your agent session after adding the server so the 12 `ticketpilot` MCP tools load.

## Troubleshooting

- **Ports below 1024 require root:** Use `--port 8080 --httpPort 8081` (handled automatically by `./start.sh`).
- **Unsupported Python version:** If the newest system Python (such as 3.15) is not found by the gateway, use Python 3.13 first on `PATH` via `~/py313`.
- **Module discovery:** The Python package requires `pyproject.toml` listing `[tool.setuptools]` packages (`["ticket_service_pkg"]`).
- **Return types (`dict`/`map` unsupported):** Graftcode does not support `dict`/`map` return types for MCP exposure, so every method returns a JSON string (`-> str`).
- **Filtered vs. unfiltered listing:** Use `list_all_tickets` when no filters are needed. When calling `list_tickets`, pass `""` for unused filters because Graftcode's MCP schema marks parameters required and maps them positionally.

## Example prompts to try

- *"Load the demo tickets and list all tickets."*
- *"Create a high-priority ticket for Aman: 'Checkout button unresponsive' — Button does nothing on click."*
- *"Show all high-priority tickets."*
- *"Add a comment from Aman on ticket 4 saying 'Reproduced on Chrome' and mark it in progress."*
- *"Search tickets for 'invoice' and summarize the queue."*

## Example run

Trimmed real outputs captured from `http://localhost:8080/mcp` via MCP `tools/call`:

1. `load_demo_data({})`
   ```json
   {"added": 3, "total": 3}
   ```
2. `list_all_tickets({})`
   ```json
   [
     {"id": 1, "title": "Login page crashes on mobile", "priority": "high", "status": "open", "assignee": "Riya"},
     {"id": 2, "title": "Invoice PDF has wrong total", "priority": "medium", "status": "open", "assignee": "Aman"},
     {"id": 3, "title": "Add dark mode", "priority": "low", "status": "open", "assignee": null}
   ]
   ```
3. `create_ticket({"title": "Checkout button unresponsive", "description": "Button does nothing on click", "priority": "high", "assignee": "Aman"})`
   ```json
   {"id": 4, "title": "Checkout button unresponsive", "priority": "high", "status": "open", "assignee": "Aman"}
   ```
4. `list_tickets({"status": "", "priority": "high", "assignee": ""})`
   ```json
   [
     {"id": 1, "title": "Login page crashes on mobile", "priority": "high", "status": "open", "assignee": "Riya"},
     {"id": 4, "title": "Checkout button unresponsive", "priority": "high", "status": "open", "assignee": "Aman"}
   ]
   ```
5. `add_comment({"ticket_id": 4, "author": "Aman", "text": "Reproduced on Chrome"})`
   ```json
   {"id": 4, "title": "Checkout button unresponsive", "comments": [{"author": "Aman", "text": "Reproduced on Chrome", "at": "2026-12-16T15:10:48"}]}
   ```
6. `update_status({"ticket_id": 4, "status": "in_progress"})`
   ```json
   {"id": 4, "title": "Checkout button unresponsive", "status": "in_progress"}
   ```
7. `search_tickets({"keyword": "invoice"})`
   ```json
   [{"id": 2, "title": "Invoice PDF has wrong total", "priority": "medium", "status": "open", "assignee": "Aman"}]
   ```
8. `summarize({})`
   ```json
   {"total": 4, "by_status": {"open": 3, "in_progress": 1}, "by_priority": {"high": 2, "medium": 1, "low": 1}, "by_assignee": {"Riya": 1, "Aman": 2, "unassigned": 1}, "urgent_open": [{"id": 1, "title": "Login page crashes on mobile", "status": "open"}, {"id": 4, "title": "Checkout button unresponsive", "status": "in_progress"}]}
   ```

Share updates with #BuildWithGraftCode
