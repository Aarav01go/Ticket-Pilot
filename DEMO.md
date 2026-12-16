# TicketPilot — 60-Second Demo Script

Use this 5-prompt walkthrough with your MCP-connected AI agent (after starting Graftcode Gateway and restarting the agent session to load the `ticketpilot` MCP server).

---

### Prompt 1 (0:00–0:10) — Seed & Inspect the Queue
> **"Load the demo tickets and show me all high-priority ones."**

- **What it does:** Calls `load_demo_data()` to seed 3 sample tickets (`#1` Login page crashes on mobile, `#2` Invoice PDF has wrong total, `#3` Add dark mode), then calls `list_tickets(status="", priority="high", assignee="")` and surfaces `#1` (assigned to Riya).

---

### Prompt 2 (0:10–0:22) — File a New Urgent Ticket
> **"Create a high-priority ticket for Aman: 'Checkout button unresponsive' — clicking Checkout on the cart page does nothing."**

- **What it does:** Calls `create_ticket(...)` with `priority="high"` and `assignee="Aman"`, creating ticket `#4` in `open` status and returning the full JSON record.

---

### Prompt 3 (0:22–0:35) — Log Findings & Start Work
> **"Add a comment from Aman on ticket 4 saying 'Reproduced on Chrome', and move it to in progress."**

- **What it does:** Calls `add_comment(ticket_id=4, author="Aman", text="Reproduced on Chrome")` and `update_status(ticket_id=4, status="in_progress")`, recording the timestamped note and updating ticket `#4`'s status.

---

### Prompt 4 (0:35–0:48) — Search Existing Issues
> **"Search tickets for 'invoice' and tell me who owns it."**

- **What it does:** Calls `search_tickets(keyword="invoice")`, returning ticket `#2` (*"Invoice PDF has wrong total"*, medium priority, `open`, assigned to Aman).

---

### Prompt 5 (0:48–1:00) — Executive Triage Summary
> **"Give me a full summary of the ticket queue and highlight everything urgent that isn't closed."**

- **What it does:** Calls `summarize()`, reporting 4 total tickets (`3` open, `1` in_progress), counts by priority (`2` high, `1` medium, `1` low) and assignee (`Riya: 1`, `Aman: 2`, `unassigned: 1`), and highlighting `#1` and `#4` under `urgent_open`.
