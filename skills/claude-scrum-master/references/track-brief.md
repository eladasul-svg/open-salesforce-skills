# Track brief template

Use for every new track (side session). The brief must stand on its own: the track starts cold, or with a fork of a long chat it shouldn't have to dig through. Fill every section; write "none" rather than dropping one.

```
Track: <short name, e.g. receipt-sender-123>
Tickets: TICKET-123 (<one-line title>), TICKET-124 (...)

Goal
<2-4 lines in plain words: what the lead saw / what the ticket asks, and the business reason.>

Context you need
- Decisions already made by the lead (quote + date): ...
- Related tickets / earlier tracks / notes files: <paths in the shared notes folder>
- Standing rules that apply: <names of notes or memory entries>

Owned area (you may change these)
- <objects / flows / classes / LWC / files>

Do NOT touch (owned by other tracks right now)
- <files + which track owns them>
- Shared files (custom labels, translation files, object translations, permission sets): stage only your own hunks; deploy them from a minimal package; check that the git hooks path is empty before committing.

Done means
- [ ] Built in <dev sandbox> per the implementer skill (flows deployed as Draft)
- [ ] Unit tests pass; coverage measured per run; testing method stated honestly
- [ ] Commit(s) on the main branch (or branch named), pushed
- [ ] Ticket comment for the reviewer (what, where, how tested, scenario checklist), in the project's comment format
- [ ] Ticket routed by this track (pre-approved): review status, reviewer with the fewest open review tickets by a fresh count, code-review sub-task if there is code
- [ ] Test records: deleted when testing is finished, or kept with a direct link in a comment to QA if QA needs them
- [ ] Notes file updated: <notes folder>/<ticket>.md
- [ ] Out-of-scope findings listed for routing, not fixed

You may NOT, without the lead's OK given in THIS session
- change ticket status/assignee beyond the pre-approved routing of its own finished tickets
- activate flows
- deploy to any shared environment
- delete data (except your own test records, see above) or run write scripts outside dry-run

Report back
First line: what you did (ticket, commit, deploy id). Then open questions (one at a time), then the notes file path. Large findings go in the notes file, not in the message.
At ~80% context: stop, write a hand-off summary (done / open / commits / ticket state / next step) to the notes folder, send it to the coordinator, then stop.
```

## Checks before sending the brief
- The owned area doesn't overlap any open track (list linked sessions and their briefs).
- `context`: fork only while the coordinator chat is short and the task leans on it; otherwise fresh with this brief.
- If the ticket is someone else's In Development ticket: the org was checked for their recent changes, and the lead agreed to take it.
