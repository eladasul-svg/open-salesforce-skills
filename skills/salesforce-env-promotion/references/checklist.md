# Pre-deploy checklist (every item comes from a real incident)

- [ ] **Source of truth:** package built from `main` at a pinned sha; no direct edits in the target; nothing retrieved from the target goes into the repo or package.
- [ ] **Preflight green**, run within the last hour (language, licenses, personas, record-type defaults, Setup Audit Trail, no other writer).
- [ ] **Capture check:** no dev change since the last tag outside `main` for the packaged components.
- [ ] **Release sha is an ancestor of `main`.**
- [ ] **LIVE items** from tickets that did not pass unit tests: held, or named in the approval question.
- [ ] **Flow references** prechecked (custom permissions, labels, createable objects); formula globals (`$Permission`, `$Label`, `$Setup`) and sub-flow names resolve to components in `main`.
- [ ] **Sub-flow graph** active and valid before any parent is activated; rollback smoke insert per triggered object after activation.
- [ ] **Source check = same** for every packaged file (a stale baseline overwrote two colleagues' org edits once).
- [ ] **Drift vs target** has no open `DRIFT` row; every `carries` row is resolved (bundle or wait).
- [ ] **CLI user language fixed** (checked before drift/validate/deploy); label-bearing types drift-checked, or the request says they were not.
- [ ] **Permission sets** = full replace: no `PS-WOULD-REMOVE`; the project's API version (an older one dropped `viewAllFields`); count `FieldPermissions` before and after. Licensed standard objects get access only from license-bound standard permission sets, which are assignments, not metadata.
- [ ] **Profiles** never by delta.
- [ ] **Apex API version** is the project's; the plan blocks on newer versions (a much newer one broke static SOQL in user mode with "No such column").
- [ ] **Tests** pass as the deploying user. Profile-name lookups must match every translated name; messages via `System.Label.get(...)`. A "List has no rows" on Profile is this trap, not a code bug.
- [ ] **Flows** go as Draft and are activated in order (sub-flows first). No flow waits longer than 24h without special approval.
- [ ] **Entitlement processes:** an active process cannot be updated: create a new versioned file, then repoint `Entitlement.SlaProcessId`. `entitlementRules` never deploy (they are global; deploying duplicates them). Before deploying a process, diff the entitlement settings (versioning, simplified SLA setup) between source and target and check that every referenced BusinessHours and Holiday exists in the target. "Succeeded, 0 errors" is not proof: retrieve the process back and diff `milestoneCompletionCriteria`, `businessHours`, `agreementType`; the deploy drops them silently when settings or references are missing.
- [ ] **Duplicate rules:** no Alert operation on objects automation writes (it blocks API and flows). Matching rules first, active, then the duplicate rule.
- [ ] **Value sets** (standard/global) replace the whole list: values only in the target vanish.
- [ ] **Translations** minimal (build trims); translation workbench and the second language active in the target. Masters in English.
- [ ] **List views** with standard picklist filters: the value is the index; check the where-condition after deploy.
- [ ] **Custom metadata records** holding user/record Ids or secrets differ per org: excluded or fixed by hand. Secrets never in tickets or commits.
- [ ] **Sites:** an LWC used by an LWR site needs `sf community publish` after deploy.
- [ ] **Case settings** (`Settings:Case`) stay in the exclude list; ship only a hand-built post package made from the target's own retrieve, changing only reviewed fields; strip the default owner, system user email, routing-address generated fields.
- [ ] **Queues:** a queue deploy replaces its members. Deploy a queue only if it does not exist in the target.
- [ ] **Destructive changes** in a separate, later release.
- [ ] **Runbook rows** for these tickets: pre-steps, order, post-steps, data/seeds. Seeds and backfills are separate approved actions.

## Pre-step catalog (changes a normal deploy cannot make)

| Need | Step |
|---|---|
| Lookup → Master-Detail | 0-nulls query → deploy that field alone, for real (check-only can't) |
| Change the global value set of an existing picklist | export → value mapping (human decision) → delete with purge → wave recreates → restore |
| Delete a field the target's Apex references | temporary target-only class variant (not in main) → delete with purge → the wave restores main's class |
| Licensed objects for the deploy user | mirror the dev CLI user's permission set licenses |
| Junction `relationshipOrder` | cannot be deployed: rebuild, or accept the difference |
