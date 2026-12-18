---
name: omnistudio-house-rules
description: "Team rules for authoring OmniStudio (standard runtime): OmniScript, Integration Procedure, DataMapper, FlexCard decisions: naming and versioning, one active version, i18n and RTL, fault handling, settings in configuration records, save-once for guest submissions, testing. Decisions and guardrails only; the step-by-step authoring lives in the vendor omnistudio-* skills. TRIGGER when building or reviewing an OmniScript, Integration Procedure or DataMapper, or reviewing one for house rules. DO NOT TRIGGER for the tool/identity choice (use omnistudio-portal-forms-architecture) or deploy/promotion (omnistudio-deploy-promotion)."
---

# OmniStudio house rules

Companion to the vendor-supplied `omnistudio-omniscript-generate`, `omnistudio-integration-procedure-generate`, `omnistudio-datamapper-generate`, `omnistudio-flexcard-generate`, `omnistudio-callable-apex-generate` and `omnistudio-dependencies-analyze` skills: use those for element syntax and scoring; this skill only adds the team's decisions. Tags: **[V]** observed in a sandbox, **[DOC]** vendor documentation, **[NOT VERIFIED]**.

## 1. Before you build
1. Confirm the runtime: retrieve `Settings:OmniStudio` (flags `enableStandardOmniStudioRuntime`, `enableOmniStudioMetadata`). Standard runtime only for LWR sites. [V]
2. Confirm the licences the building and running users need (designer vs runtime permission set licences) and that the target users can legally use them.
3. Confirm the decision in `omnistudio-portal-forms-architecture` (a guest OmniScript on LWR was blocked in one org: do not build a guest form before the spike gate passes).
4. Check the standard-before-custom rule: Flow or a list/report may serve the need.

## 2. Naming and versioning
- Type and SubType: alphanumeric, no spaces or special characters (metadata validation blocks them, and names are used in file names). [DOC] An underscore prefix was not tested. [NOT VERIFIED]
- File/unique name pattern `Type_SubType_Language_Version`; DataMapper `Name_Version`. [V]
- Exactly one active version per Type/SubType/Language. A new version = new file, activate after verification; never edit an active version in place (the platform refuses to update or delete an active OmniScript/IP: deactivate first). [V]
- Never hard-code record ids, user ids or org-specific URLs; use configuration records or named credentials.
- Prefix test/spike components with `TEST` so they are easy to find and delete. Delete them when the spike ends.

## 3. Integration Procedures and DataMappers
- Business logic that must be unit-tested or needs `without sharing` goes into callable Apex behind an IP; keep IP/DataMapper for orchestration and simple mapping.
- A DataMapper runs with the user's permissions; field-level security must exist for every mapped field. For a guest user a DataMapper was blocked by a platform access check in one org. [V]
- Every IP step that can fail has an error path and a friendly, localisable message. No raw platform error text to the end user.
- One Remote Action / callable class per integration boundary; it must be `global` and implement `System.Callable` for the standard runtime. [V] Add the Apex class access through a permission set, not the profile.
- Run an IP from tests with `omnistudio.IntegrationProcedureService.runIntegrationService(key, input, options)`; run a DataMapper with `omnistudio.DRGlobal.process(input, name)`. [V]

## 4. OmniScript design rules
- One step = one decision; a progress/step chart on forms longer than 3 steps. No decorative page header on a one-off page.
- Save once at the end for submissions by users who cannot read back (guests); no per-step saves, no saved sessions for guests. [DOC]
- Validation in the script is a convenience; the authoritative validation is server side (Apex/IP).
- Thresholds, limits, document lists and wording that the business changes live in configuration records (custom metadata), never in script properties. Sample values are flagged as samples.
- Do not redirect a guest to the record they just created. [DOC]
- File elements: set size/type limits in the server logic as well; guest upload has extra prerequisites and failed in one org. [V one org]

## 5. Language, translation, RTL
- The OmniScript `Language` list has no Hebrew (or Arabic): use `English` as the master and translate, or `Multi-Language`. [V]
- Embedded component has a language attribute and a direction attribute (`ltr`/`rtl`); the LWR builder component has "Language Direction". [DOC] Hebrew RTL rendering of OmniScript elements on LWR: [NOT VERIFIED]; verify visually in the target browser(s) before sign-off.
- Hebrew literals in element labels render in the builder preview. [V, admin only] Custom Labels or translation workbench for OmniScript text: [NOT VERIFIED].
- Site default language can break the LWR theme layout for RTL languages (observed with a Hebrew default); test with the default language set both ways. [V]
- If standard elements render RTL poorly, use a custom LWC for that element (a custom LWC inside an OmniScript on LWR needs the nested-component workaround in the vendor LWR considerations). [DOC]

## 6. Fault handling
- IP Action in an OmniScript: set failure messages and a navigation target for failure ("Try again" / "Contact us" step).
- Never show stack traces, ids or class names to the user.
- Log technical detail server side (no personal data in logs), keep a correlation key the user can quote.

## 7. Testing
- Apex tests for every callable class (new classes at the team's pinned API version; check the user-mode default of newer API versions).
- A deploy check-only of IP/OmniScript fails on a missing dependency until the dependency exists and is active: validate in order (see `omnistudio-deploy-promotion`). [V]
- End-to-end UI tests (vendor UTAM support) or a manual walkthrough as the **real user type** (guest in a private window, authenticated external user), not only as an admin: the builder preview runs as the admin and hides access failures. [DOC, V]
- A blank component with no console error usually means an access failure. [DOC, secondary]

## 8. After a change
- On LWR, re-publish the site after any OmniScript/FlexCard change (child components too). [DOC]
- Re-run the user-type walkthrough; record result in the ticket.
