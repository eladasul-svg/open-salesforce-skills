# Proposal file layout

One proposal per file: `<librarian-home>/proposals/YYYY-MM-DD/NN-<slug>.md`. One file means one decision.

```markdown
# <type>(<skill>): <short imperative title>

- id: YYYY-MM-DD-NN
- track: private | public
- status: open
- target: skills/<skill>/<file>   base-hash: <sha of the file as read>
- scrub: CLEAN | BLOCKED | NOT APPLICABLE   (scan summary line, copied from the script)

## Evidence
- Sources by reference only: memory file name, commit hash, PR number, count of occurrences.
- Evidence count: N. Counter-case: <when would this rule be wrong?>
- One-line generic restatement of the lesson (no quotes, no names).

## Diff
(unified diff against the current text of the target file)

## Why now
<what changed since the last run>

## Risk
<too broad? too narrow? overlaps with another rule? could it widen what an agent may do alone?>

## Decision
approve with:  apply <id>
reject with:   reject <id> <reason>
```

Types follow Conventional Commits: `fix` (a rule was wrong or weak), `feat` (new rule or skill), `docs`, `refactor` (move detail to references), `chore` (hygiene).

Rules for writing one:

- The diff is against the file as it is at write time. `apply` re-checks the base hash and refuses if it changed.
- A proposal with a `BLOCKED` scrub status can never go to the public track. Fix the text or drop it.
- Never put raw private text in the evidence section.
- Do not write a proposal that duplicates an open one or one the human rejected (check state).
- Prefer the smallest diff that fixes the failure.
