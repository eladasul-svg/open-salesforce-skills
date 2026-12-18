# OmniStudio review checklist (copy into the PR/ticket)

- [ ] Runtime confirmed (standard); settings retrieved.
- [ ] Decision doc exists (identity + tool); spike gate result linked.
- [ ] Names alphanumeric, one active version, no hard-coded ids.
- [ ] Every IP/DataMapper/Remote Action step has an error path with a localisable message.
- [ ] Business-changeable values in configuration records; samples flagged.
- [ ] Server-side validation exists for every client-side rule.
- [ ] Guest/anonymous path: save once, no read-back, no record redirect; see omnistudio-guest-security-checklist.
- [ ] Translation + RTL checked visually (English master, target language).
- [ ] Apex tests for callable classes; IP/DataMapper executed from a test or the debugger.
- [ ] Site re-published; walkthrough done as the real user type.
- [ ] TEST components deleted or listed as kept with reason.
