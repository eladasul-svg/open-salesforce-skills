---
name: omnistudio-portal-forms-architecture
description: "Decision guide for public/resident forms on an Experience Cloud LWR site: OmniScript vs Screen Flow vs custom LWC + Apex, anonymous (guest) vs verified identity, and why means-test (income) forms need identity verification and OTP. TRIGGER when asked to design or choose the tool/identity model for a citizen-facing form, portal intake, income test or eligibility form, or whether OmniStudio can run for unauthenticated users. DO NOT TRIGGER for authoring an OmniScript (use omnistudio-house-rules) or deploying one (omnistudio-deploy-promotion)."
---

# Portal forms architecture: tool and identity decision

Decide **what kind of form it is and who the user is** before choosing OmniScript, Flow or LWC. Facts are tagged: **[V]** observed in a real org during a spike, **[DOC]** from vendor documentation, **[NOT VERIFIED]** nobody has proven it. Do not promote a [NOT VERIFIED] line to a design assumption: turn it into a spike or a vendor support question (section 6).

## 1. Classify the form (3 classes)

| Class | Example | Stores personal data | Minimum identity |
|---|---|---|---|
| A. Information / calculator | "Am I probably eligible?", fee estimator | no (nothing saved) | anonymous |
| B. Personal-data submission | report a problem with contact details, simple request | yes | anonymous with abuse protection, or email/phone OTP |
| C. Decision-relevant, PII + files | means test (income), benefit or discount application, ownership change | yes: national ID, income, documents | **national ID + OTP at least; prefer an authenticated external user** |

Rule: a class C form is never a true anonymous guest form. The guest security model (section 4) cannot give read-back, ownership, or per-person rate limits, and ID + mobile number without an OTP lets anyone file in someone else's name.

## 2. Identity ladder

1. Anonymous guest (shared site guest user).
2. Email or phone OTP (proves a channel, not a person).
3. National ID + OTP to a registered phone (a custom identify step in front of the form; you need an attempt log and a token).
4. Authenticated external user (login; licence cost, but the guest limits mostly disappear).

Pick the lowest rung that the form class allows (table above). Anything that shows a person's existing data back to them (drafts, status, previous submissions) needs rung 3 or 4.

## 3. Tool ladder (when the team prefers declarative first)

1. **Screen Flow** in the site: fine for class A and for guest-safe flows without data access. Official guest-flow guidance is thin: keep sensitive DML in a separate autolaunched flow, grant the flow explicitly, and test as guest. [DOC, secondary]
2. **OmniScript** (with Integration Procedures / DataMappers): choose it when the licence is confirmed, the org is on the **standard runtime**, the capability is enabled for the LWR site, and a spike passed (section 5). It adds a designer, step chart and reusable IP/DataMapper assets; it does **not** remove any guest-security constraint.
3. **Custom LWC + Apex**: choose it when you need control the platform does not give a guest: CAPTCHA/bot check, signed token, per-token rate limit, RTL layout, file handling rules, or a custom identify step.

Combination that is usually right for class C: an identify step (ID + OTP, token) in a custom component, then the form (OmniScript or LWC) running under that token or as an authenticated user, with the save done once at the end by a single Apex entry point.

## 4. What the guest model allows (applies to every tool)

[DOC] unless marked.
- One shared guest user per site. Guest object permissions are Read and Create only (no Edit, Delete, View All, Modify All, even through permission sets).
- Guest record access is Private by default; Read only through criteria-based guest sharing rules, which expose **every** matching record to **anyone** on the internet.
- The guest cannot own records (records go to the site's default owner) and loses access to a record right after creating it: no redirect to the record page, no "read back what I submitted".
- Apex callable by a guest must be `with sharing`; a narrow `without sharing` create path is the documented exception. Later access to a created record must use an encrypted token, never a raw record id.
- No native CAPTCHA and no published per-guest rate limit were found. [NOT VERIFIED]
- Guest file upload has extra prerequisites and fails with 403 in at least one org even when they are met. [V, one org]

## 5. Spike gate before choosing OmniScript for guests

Run in a sandbox, record each line pass/fail/blocked:
1. Which runtime (standard vs managed package) and is the metadata API on. [V: queryable in minutes, see omnistudio-deploy-promotion]
2. A guest on a **new, default** LWR site opens an OmniScript. Observed in one org: the generated component request returned HTTP 401 for a guest even with every documented grant (object read + field read, class access, sharing rule, licence assignment), and the published site did not serve it for logged-in users either; only the builder preview rendered. [V, one org] Probable cause: the capability must be enabled by vendor support for LWR. [NOT VERIFIED]
3. Integration Procedure / DataMapper for a guest user. Observed: IP call returned nothing and DataMapper raised a platform access exception for a guest even with read on all OmniStudio objects and fields; the system permission that would allow it could not be assigned to a Guest User licence. [V, one org]
4. Hebrew/RTL rendering and translation (see omnistudio-house-rules).
5. Save path and file upload as guest.
6. The deploy chain reaches a second sandbox (omnistudio-deploy-promotion).

If item 2 is blocked, stop the guest-OmniScript idea and use the identity ladder (rung 3/4) or a custom LWC; keep OmniScript for internal/authenticated use.

## 6. Open questions to send to the vendor / account team
- Is the OmniStudio licence valid for unauthenticated guests? [NOT VERIFIED]
- Support enablement for OmniScript on LWR: required today? guest supported? [DOC says contact support; guest not stated]
- Guest + Integration Procedure / DataMapper behaviour, rate limits, CAPTCHA options. [NOT VERIFIED]
- Privacy and retention rules of the data owner for ID numbers, income and uploaded files (legal, not technical).

## 7. Process rules
- Do not copy the paper form 1:1; propose the better flow and ask the business owner.
- Missing client material (thresholds, document lists) never blocks the build: use sample values from configuration records, flag them, and record the gap as a ticket.
- Record the decision and every [NOT VERIFIED] item as tech-debt/gap tickets.

Related: `omnistudio-house-rules`, `omnistudio-deploy-promotion`, `omnistudio-guest-security-checklist`. Evidence details: `references/spike-evidence.md`.
