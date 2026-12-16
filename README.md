# TicketPilot

Track: PS11 (AI Agents & MCP), Build with GraftCode hackathon

TicketPilot is an AI-managed support ticket service backed by a plain Python class (`TicketService`). Graftcode Gateway (`./gg`) inspects the Python module and exposes all 11 static methods directly as MCP tools so an AI agent can triage, update, comment on, search, and summarize tickets in plain English. There are no custom tool wrappers, no REST endpoints, and no MCP server boilerplate—public static methods become MCP tools automatically.

## Architecture

```text
+----------+       MCP (/mcp)       +------------------------+       Python       +-----------------------+
| AI agent | ---------------------> | Graftcode Gateway (gg) | -----------------> | TicketService (Python)|
+----------+   Streamable HTTP      +------------------------+   Static Methods   +-----------------------+
                                               |
                                               v
                                    Vision UI (localhost:8080)
```

## Available MCP Tools

1. `create_ticket(title, description, priority="medium", assignee=None)` — Create a new ticket with optional priority (`low`, `medium`, `high`) and assignee; returns the ticket as JSON.
2. `list_tickets(status=None, priority=None, assignee=None)` — List tickets sorted by urgency (`high` first, then ID), optionally filtered by status, priority, or assignee.
3. `get_ticket(ticket_id)` — Get full details for a single ticket, including comments, as JSON.
4. `search_tickets(keyword)` — Find tickets whose title or description contains the keyword; returns a JSON array.
5. `update_status(ticket_id, status)` — Change a ticket's status to `open`, `in_progress`, or `closed`.
6. `update_priority(ticket_id, priority)` — Change a ticket's priority to `low`, `medium`, or `high`.
7. `assign_ticket(ticket_id, assignee)` — Assign a ticket to a person by name.
8. `add_comment(ticket_id, author, text)` — Append a timestamped comment to a ticket.
9. `delete_ticket(ticket_id)` — Permanently delete a ticket by ID and return a JSON confirmation.
10. `summarize()` — Return JSON totals by status, priority, and assignee, plus open high-priority tickets.
11. `load_demo_data()` — Seed 3 sample tickets so the agent has initial data to work with.

## Setup

1. Sign up at [portal.graftcode.com](https://portal.graftcode.com), create a project, and generate a project key.
2. Copy `.env.example` to `.env` and paste your project key into `GC_PROJECT_KEY`:
   ```bash
   cp .env.example .env
   ```
3. Install Graftcode Gateway (`gg`) in the project directory:
   ```bash
   curl -fsSL https://grft.dev/get | sh
   ```
   Choose **option 2** during installation.
4. Install Python development headers so the native launcher can bind to `libpython`:
   - Fedora / RHEL: `sudo dnf install python3-devel`
   - Debian / Ubuntu: `sudo apt-get install libpython3-dev`
5. Ensure Python 3.13 is first on `PATH` and start the gateway:
   ```bash
   mkdir -p ~/py313 && ln -sf /usr/bin/python3.13 ~/py313/python3
   PATH=~/py313:$PATH nohup ./gg --runtime python --modules . --port 8080 --httpPort 8081 --GV > gg.log 2>&1 &
   ```
6. Open Graftcode Vision in your browser at `http://localhost:8080`.
7. Connect your MCP client to `http://localhost:8080/mcp` (both `http://localhost:8080/mcp` and `http://localhost:8081/mcp` expose the Streamable HTTP MCP endpoint; `/mcpport` reports `8080`):
   - **Antigravity CLI (`agy`)**:
     ```bash
     agy mcp add --type http ticketpilot http://localhost:8080/mcp
     ```
   - **Claude Code**:
     ```bash
     claude mcp add --transport http ticketpilot http://localhost:8080/mcp
     ```

## Troubleshooting

- **Ports below 1024 require root:** Default ports (`80`/`81`) require elevated privileges on Linux, so always pass `--port 8080 --httpPort 8081`.
- **Unsupported Python version:** If a newer system Python (such as 3.15) is not recognized by the gateway runtime, symlink Python 3.13 into `~/py313/python3` and prepend `~/py313` to `PATH`.
- **Missing `pyproject.toml`:** Graftcode Gateway requires `pyproject.toml` defining `[tool.setuptools]` packages (`["ticket_service_pkg"]`) to discover and load the Python package.
- **Return types (`dict`/`map` unsupported):** Graftcode does not support `dict`/`map` return types for MCP tools, so every `TicketService` method serializes its output as a JSON string (`-> str`).
- **Optional filter parameters in `list_tickets`:** Graftcode's MCP `inputSchema` marks all method parameters as `required` and maps parameters positionally. Pass `""` for unused filters (e.g., `{"status": "", "priority": "high", "assignee": ""}`) rather than omitting keys.

## Example Prompts to Try

- *"Load the demo tickets and give me a quick summary of what's urgent."*
- *"Create a high-priority ticket titled 'Checkout button unresponsive' assigned to Aman."*
- *"Show me all high-priority tickets."*
- *"Add a comment from Aman on that checkout ticket saying 'Reproduced on Chrome', and mark it in progress."*
- *"Search for any tickets mentioning invoice, then summarize the whole queue."*

## Real End-to-End MCP Outputs

Verified directly against `http://localhost:8080/mcp` via MCP Streamable HTTP (`tools/call`):

1. **`load_demo_data({})`**
   ```json
   {"added": 3, "total": 3}
   ```

2. **`create_ticket({"title": "Checkout button unresponsive", "description": "Clicking Checkout on the cart page does nothing", "priority": "high", "assignee": "Aman"})`**
   ```json
   {"id": 4, "title": "Checkout button unresponsive", "description": "Clicking Checkout on the cart page does nothing", "priority": "high", "status": "open", "assignee": "Aman", "comments": [], "created_at": "2026-12-16T14:59:59", "updated_at": "2026-12-16T14:59:59"}
   ```

3. **`list_tickets({"status": "", "priority": "high", "assignee": ""})`**
   ```json
   [
     {"id": 1, "title": "Login page crashes on mobile", "description": "App closes after tapping Sign in", "priority": "high", "status": "open", "assignee": "Riya", "comments": [], "created_at": "2026-12-16T14:59:59", "updated_at": "2026-12-16T14:59:59"},
     {"id": 4, "title": "Checkout button unresponsive", "description": "Clicking Checkout on the cart page does nothing", "priority": "high", "status": "open", "assignee": "Aman", "comments": [], "created_at": "2026-12-16T14:59:59", "updated_at": "2026-12-16T14:59:59"}
   ]
   ```

4. **`add_comment({"ticket_id": 4, "author": "Aman", "text": "Reproduced on Chrome"})`**
   ```json
   {"id": 4, "title": "Checkout button unresponsive", "description": "Clicking Checkout on the cart page does nothing", "priority": "high", "status": "open", "assignee": "Aman", "comments": [{"author": "Aman", "text": "Reproduced on Chrome", "at": "2026-12-16T14:59:59"}], "created_at": "2026-12-16T14:59:59", "updated_at": "2026-12-16T14:59:59"}
   ```

5. **`update_status({"ticket_id": 4, "status": "in_progress"})`**
   ```json
   {"id": 4, "title": "Checkout button unresponsive", "description": "Clicking Checkout on the cart page does nothing", "priority": "high", "status": "in_progress", "assignee": "Aman", "comments": [{"author": "Aman", "text": "Reproduced on Chrome", "at": "2026-12-16T14:59:59"}], "created_at": "2026-12-16T14:59:59", "updated_at": "2026-12-16T14:59:59"}
   ```

6. **`search_tickets({"keyword": "invoice"})`**
   ```json
   [{"id": 2, "title": "Invoice PDF has wrong total", "description": "Tax is counted twice", "priority": "medium", "status": "open", "assignee": "Aman", "comments": [], "created_at": "2026-12-16T14:59:59", "updated_at": "2026-12-16T14:59:59"}]
   ```

7. **`summarize({})`**
   ```json
   {"total": 4, "by_status": {"open": 3, "in_progress": 1}, "by_priority": {"high": 2, "medium": 1, "low": 1}, "by_assignee": {"Riya": 1, "Aman": 2, "unassigned": 1}, "urgent_open": [{"id": 1, "title": "Login page crashes on mobile", "status": "open"}, {"id": 4, "title": "Checkout button unresponsive", "status": "in_progress"}]}
   ```

Share updates with #BuildWithGraftCode
