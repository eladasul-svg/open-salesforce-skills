# Cost and failure modes

Numbers are estimates, not measurements. Measure the first 10 runs and write a per-run budget into the project profile.

## Cost

| Run | What happens | Rough size |
|---|---|---|
| No-change day | State check and hygiene script only | No model call |
| Typical private day | A handful of new memory or notes files, the diff of changed skills, the matching skill sections | 50k-150k input tokens, under 10k output |
| Each contributor PR | Mechanical checks, then one quality read | 20k-50k tokens |
| Weekly deep pass | Trigger health, staleness with web search | 200k-400k tokens |

Controls: watermarks, read only the matched skill section (not whole skills), a cap on files read per run, a cap of 5 proposals, extended web search only in the weekly pass, counting transcripts with a script rather than reading them.

## Failure modes

| Failure | Mitigation |
|---|---|
| Private data leaks into a proposal | Two tracks, promotion queue, deterministic scan that fails closed, human reads the final diff, CI repeats the public patterns, matched values never printed |
| Prompt injection through a PR, issue, note, transcript, or web page | Data-only handling, no execution, no secrets in the run, read-only tools plus writes only inside `<librarian-home>`, high-risk flags, human merge |
| Too many proposals | Cap per run, rank by evidence, dedupe, remember rejections with reasons |
| A wrong or over-general rule from one incident | State evidence count and a counter-case; one-off lessons wait on the `watch` list until seen twice |
| SKILL.md grows past 500 lines | Hygiene check; proposals prefer moving detail to `references/` |
| Proposal conflicts with edits others made meanwhile | Diff stored with a base hash; `apply` re-checks and refuses if it changed |
| Private and public copies drift | Report as a proposal, never sync by itself |
| Unused skill misread as dead | Report as a question with the count; description changes only after the 20-query check |
| Scheduled run silently fails | Digest is always written ("ran, no change" counts); state records last success; a missing digest for two days is the alarm |
| Staleness check cites a wrong "current" fact | Proposal needs a source link and read date; human approves |
| Scanner gives a false sense of safety | It finds shapes, not meaning; the semantic check and the human read stay mandatory; a clean scan is necessary, never sufficient |
| Scanner itself broken or fed bad input | Exit code 2 and any unreadable, binary, or undecodable file count as failure |
| Denylist stale | Review it when people, orgs, or customers change; an empty denylist is rejected as a mistake |
| Transcript format changes | Inspect record keys first; report a mismatch instead of guessing |
| Cost creep | Budgets in the profile, weekly measurement of actual use |
