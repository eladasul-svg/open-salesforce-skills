# Status report template

Write it in the lead's language. Short. One line per item. Ticket keys as written in the ticket system, sessions linked. Numbers fetched fresh, with the time.

```
## Status <date> <time>

### Waiting for you (<n>)
1. **TICKET-123 – <topic>**: <the question in one line>. Recommendation: <option> (<short reason>). Waiting in: <link to the session>
2. **Activation approval**: <which flows>, to be approved inside <the session> only.

### Done since the last report
- TICKET-123 – <what was built> → review with <name> (commit <hash>, deploy <id>)
- TICKET-124 – moved to the QA environment → QA with <name>

### In progress
- <track link>: TICKET-125 – <next step>

### Blocked
- TICKET-126 – blocked by <what>; who unblocks: <who>

### Findings for routing
- <finding> (found by <track>) → proposal: new bug / tech-debt sub-task / to track <x>

### Load (fetched from the ticket system at <time>)
Review queue: <name> <n> | <name> <n>. Transfer queue: <n>.
```

Rules:
- "Waiting for you" comes first, and holds only real decisions or approvals, each with a recommendation.
- Never write "done" for a ticket whose comment, commit or test was not checked.
- If nothing changed in a section, drop it rather than writing "none".
