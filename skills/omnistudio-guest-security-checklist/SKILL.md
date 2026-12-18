---
name: omnistudio-guest-security-checklist
description: "Security review checklist for unauthenticated (guest) forms on Experience Cloud, including OmniStudio-based ones: guest profile and permission set hygiene, sharing rules, default owner, no read-back, Apex class exposure, tokens, rate limits, file upload, PII handling, monitoring and kill switch, plus the tests to run as a guest. TRIGGER when reviewing, hardening or signing off a guest/public form, guest profile, guest sharing rule or guest-callable Apex, or before opening an Experience site to anonymous users. DO NOT TRIGGER for internal-only apps."
---

# Guest form security checklist

Use as a sign-off list. Tags: **[DOC]** vendor documentation, **[V]** observed in a sandbox, **[NOT VERIFIED]**. A reviewer other than the builder signs it off. Every "no" becomes a ticket; a missing control on a class C (PII + files, see `omnistudio-portal-forms-architecture`) form blocks go-live.

## A. Profile and permissions
1. Guest profile starts at zero: no object, field, Apex or flow access by default. [V: a fresh LWR site guest profile had 0 object permissions, API Enabled off, Run Flows off]
2. Object permissions Read/Create only; Create only where the form saves. No Edit/Delete/View All/Modify All (not grantable to guests). [DOC]
3. Field-level security reviewed per object; sensitive fields not readable. Apply the platform's guest PII masking/field-set feature where available in your release. [DOC]
4. Default record type is not the Master; one explicit type for guest creates.
5. API Enabled off for the guest; "public API access for guests" site preference off unless a documented component needs it (file upload config did). [DOC, V-prior]
6. Run Flows off unless needed; if needed, only named flows, no pause elements, avoid system-context flows. [DOC]
7. Apex class access only for classes the guest must call, via a permission set (not blanket on the profile). [DOC]
8. Remove unused Visualforce pages, self-registration pages and unused permission sets from the guest.
9. Guest permission sets are allowed; they are separate from the profile. A PS carrying the OmniStudio runtime system permission cannot be assigned to a Guest User licence. [V]

## B. Records and sharing
10. Guest org-wide default Private; no public groups/queues for guest access; no manual or Apex sharing to guests. [DOC]
11. Guest sharing rules are criteria-based, as narrow as possible, and never on objects that hold personal data. Run the platform's guest sharing rule access report. [DOC]
12. Default record owner set to an active internal user or queue; the site guest never owns records; automation uses `CreatedById`, not `OwnerId`. [DOC]
13. After create, the guest can no longer read the record: the UI must not redirect to it and must not rely on read-back. [DOC]
14. If a later guest view/update is needed: encrypted record token (record id plus time stamps) with server checks; never raw ids. [DOC]

## C. Apex and integration
15. Guest-callable Apex is `with sharing`; a `without sharing` path is allowed only for narrow create (and same-transaction update) on just-created records. [DOC]
16. Every call after identification carries a signed token validated server side; the identify call and catalog reads are the only token-less methods.
17. Per-token and per-IP-less rate limit or attempt log on identify, OTP and submit; documented lockout. Platform per-guest limit not published. [NOT VERIFIED]
18. Input validation and size limits server side; bulk safe; no user-controlled SOQL/field names.
19. Integration Procedures and DataMappers: for a guest they were blocked by a platform access check in one org; if a design relies on them for a guest, prove it in a sandbox first. [V one org]
20. No secrets, named-credential details or internal ids in client-visible JSON.

## D. Abuse protection
21. A bot control in front of record creation (CAPTCHA, signed token, referral code, or an upstream WAF/CDN). Native form CAPTCHA not found. [NOT VERIFIED]
22. OTP via a provider with its own throttling for class C; no OTP in logs.
23. Draft cleanup job for unsubmitted data; retention rule from the data owner.

## E. Files
24. Guest upload prerequisites met (site setting, guest sharing, custom field mapping, LWR opt-in); in one org upload still returned 403: test early. [DOC, V one org]
25. Guest uploads are viewer-only, guests cannot delete; ownership assigned by trigger/flow to an internal user; size and type limited server side. [DOC]
26. Audit public links/distributions; EXIF/location data is not stripped; virus scanning is not native. [DOC, NOT VERIFIED native scanning]

## F. PII
27. Collect the minimum; no PII in debug logs, error emails, flow fault emails or URL parameters.
28. If Shield encryption is used, check the limits (probabilistic fields not filterable; criteria in sharing rules). Licence not verified. [NOT VERIFIED]
29. Privacy/legal review for the jurisdiction (retention, consent text, access requests). Technical docs do not cover this. [NOT VERIFIED]

## G. Monitoring and kill switch
30. Event monitoring/anomaly events if licensed; scheduled review of guest-created records and guest sharing rules.
31. Kill switch documented and tested: untick "guests can see and interact with the site without logging in", or set the site to maintenance. [DOC]

## H. Tests as a real guest (incognito, no session)
32. Form loads, submits, record created with default owner, no read-back, no redirect.
33. Direct URL/API probes: other records, other objects, API endpoints return nothing (401/403).
34. Replayed or tampered token is rejected; rate limit triggers.
35. Large/disallowed file rejected; allowed file stored with internal owner.
36. Builder/admin preview is **not** evidence: it hides access failures. [V, DOC]

Related: `omnistudio-portal-forms-architecture`, `omnistudio-house-rules`.
