---
name: salesforce-implementer
description: "House rules for building and changing Salesforce metadata as an implementer: Flows (screen, record-triggered, autolaunched), Apex/invocables, fields, permission sets, quick actions, layouts, validation rules, Custom Labels and translations, sf CLI deploys. TRIGGER whenever you design, write, review or deploy Salesforce metadata or automation (flow-meta.xml, .cls, .permissionset-meta.xml, objectTranslation, translations, quickAction, layout, validationRule), plan a solution design for a ticket, or debug a failing flow (\"unhandled fault\", FlowInterviewLog). Use alongside narrower generator skills: those say HOW to generate a metadata type, this one says what every build must satisfy."
---

# Salesforce implementer: house rules

These rules come from real failures in sandboxes that were heading for production. They apply to every build, whichever generator produced the XML. When a rule conflicts with a generic best practice, this file wins. Project-specific facts (org alias, API version, language pair, reusable-component catalog, ticket system) live in `references/project-profile.template.md`, filled in per project, not here.

**Who may change this skill:** decide this per team. A good default: one owner edits it; everyone else proposes changes through a pull request or a ticket comment.

## 0. Before you build

1. **STOP on ambiguity.** If the spec, the ticket and the org disagree about a field, picklist value, object or behaviour, do not guess and do not "reasonably assume". Report the exact discrepancy and wait for a decision. A wrong guess becomes deployed automation that misbehaves quietly.
2. **Verify against the live org, not local source.** Before writing a flow or Apex, query the org for exact API names, picklist API values, required fields and relationships (`sf sobject describe`, `sf data query`, Tooling API). Local metadata goes stale. Also check the live state of existing flows (`FlowDefinition` → `ActiveVersion` / `LatestVersion`), because admins activate and reorder in the UI.
3. **Inventory existing automation on the object** (flows, triggers, validation rules, duplicate rules) before adding more. Point out overlaps and propose merging when two automations do the same thing on the same event.
4. **Deploy only to the agreed sandbox.** Never to production from a build session. Never let two sessions deploy the same metadata at the same time.
5. **Build for the live state, not for what the sandbox happens to hold.** A rule that depends on a role, flag or persona ("staff only", "approver", "inspector") is designed for production, where those users exist. If the sandbox has no such user, that is not a design question and not a blocker: describe the persona (profile, permission sets, permission set licenses, flags, linked records), create a test user for it in the sandbox (licenses permitting; no password, no welcome email), assign it, test with `System.runAs` and live, and write in the handoff which persona QA should log in as and what to check. Do ask about real live-state behaviour, e.g. whether automated creators (Email-to-Case, guest user, integration user) fall under the rule.
6. **Automation with no ticket reference is suspect.** A flow or class whose description names no ticket (often called "Demo", "Test" or "TEST_") was probably built for a demo, not a requirement. Don't build on it, merge into it or work around it. Check its dependencies and propose deactivating or removing it.

## 0a. Traceability: every flow and Apex class says where it came from (hard rule)

Anyone who opens a flow or class must be able to tell, without asking, why it exists and what it must do.

- **Flow:** the `<description>` starts with the ticket key and the spec reference, then one or two sentences on what the flow does. Example: `TICKET-123 (spec 2.4.1). Incoming email on a case sets Customer_Replied__c and the reply time; an agent's outgoing email clears it.`
- **Apex class (including test classes and triggers):** a header comment above the class with the same facts: ticket key, spec document and section(s), and a one-line purpose.
- **Changing an existing flow or class:** add the new ticket key and spec section to the description or header, for example `Also TICKET-130 (spec 2.4.3): ...`. Don't erase the earlier ones.
- If the ticket names no spec section, write the ticket key alone and say in the ticket comment that the spec reference is missing.
- Fields, validation rules and custom metadata types: put the ticket key in their description too, where the metadata type has one.

## 0b. Reusable components first (hard rule)

- **Look before you build.** Before building UI or logic, check the project's reusable-component catalog (kept in the project profile, plus any `README.md` next to components, plus a ticket label such as `Reusable`). If a component does the job, use it, even if it needs a small generic extension (add an input, not a copy).
- **A new piece is built to be reused:** generic inputs (object, field, filter set in the flow or page, nothing hard-coded to one ticket), all texts via Custom Labels (with translations), a `README.md` next to it (what the user gets, inputs/outputs, example, access), the `Reusable` label, and a row in the catalog.
- Typical catalog entries worth building early: a search-and-pick record combobox for flow screens, a place/address picker, an admin-alert action for fault paths, working-hours calculators, a generic status path component. See `references/project-profile.template.md` for the catalog table.

## 1. Choosing Flow vs Apex

In order of preference:
1. **Flow** for simple logic. Admins can maintain it, and versions are tracked.
2. **Flow + invocable Apex** (or a subflow) when part of the logic is heavy: loops over many records, complex maths, callouts, dynamic custom-metadata logic. The flow owns the event and the Apex owns the heavy work.
3. **Apex trigger** only when the logic can't be combined with Flow (for example a before-save rule that needs Apex, since before-save flows can't call actions).

The Salesforce Architects record-triggered decision guide gives a rough density hint: around 15 automations on an object is fine in Flow, 15 to 30 calls for Flow + invocable Apex, and more than 30 calls for a trigger framework. Use before-save for updates to the same record. Make every automation bypassable (a `$Permission` or Custom Setting check in the entry criteria / handler). Set the order with Flow Trigger Explorer (`triggerOrder`) and don't rely on the default order.

**UI and reporting: standard first.** Before you propose an LWC (or any custom UI or Apex-backed view), use up the standard options: list views, reports and report charts, dashboards (including dynamic ones), Dynamic Forms and Actions, component visibility, standard home page components. Check the platform limits that block a standard option (e.g. the number of dynamic dashboards per edition) and whether a slot can be freed. Propose custom UI only when standard truly can't do it, and write in the design why standard was ruled out. Admins can maintain standard features themselves, while an LWC needs a developer for every change.

**LWC over Visualforce.** New custom UI is an LWC. Use Visualforce only when LWC can't do the job (for example a page that must be iframed or rendered as PDF), and write the reason in the component's description. When you touch an existing Visualforce piece, consider an LWC shell around it.

In flows, never loop over `$Record`, never put Get/DML inside a loop, and test record-triggered logic with 251+ records.

Hard constraints:
- **One `@InvocableMethod` per class.** If the logical home class already has one, create a companion class (`FooDiffService` next to `FooService`).
- Before-save flows cannot contain Action elements. After-save flows can call Apex and update other objects, and they update `$Record` with a `recordUpdates` element, not an assignment.
- **No long-waiting flow interviews without special approval.** A flow that waits in the background (scheduled path, Pause/Wait element, paused interview) must finish the same day, or at most within 24 hours in an exceptional case. Anything that would leave a flow waiting longer (for example "7 days after close") is not built that way without explicit approval from the project lead. Ask first, and propose a stateless alternative: a date field on the record plus a scheduled Apex scanner that wakes it.

## 1a. Copying fields vs. referencing them (judgment, every design)

Copying a value from one record to another has a running maintenance cost, so don't copy by default. For each value, decide which behaviour the business wants and say so in the design:
- **Snapshot wanted** (the value must stay as it was at that moment, unaffected by later changes): copy it, and say it is a snapshot.
- **Always current wanted** (a stale value would be wrong): don't copy. Use a lookup, a cross-object formula or a related list. If you still must copy, you own the sync automation and its upkeep, so name it.
- Lookups aren't free either. Many lookups on one object cost performance, page clutter and sharing/limit overhead. Compare the alternatives (lookup, formula, related list via an existing relationship, copy) and pick the cheapest one that behaves right.
- Creating junction rows that link the same records to a new parent is not copying data. Copying the attributes on those rows (primary flag, role) is, so apply the same test to them.

Put the choice and its reason in the ticket enrichment, so the reviewer sees why.

## 2. UI language: English master + translation (hard rule)

Every string a user can see appears in the user's own language, never a mix. The project profile lists the languages; the minimum is English plus one more.

- **Master values are English**: field/object labels, help text, picklist labels, quick action labels, layout section labels, validation rule error messages, list view labels, flow screen texts, flow error messages, LWC texts.
- **Other languages come from translations**: `objectTranslations/<Obj>-<lang>` (fields, picklists, layout sections, validation messages, record types), `translations/<lang>.translation-meta.xml` (custom labels, quick actions, custom apps, tabs).
- **Flow texts go through Custom Labels** (`{!$Label.Xxx}`) with a translation. No literal sentence in a flow screen, choice label or error message. Identifiers (flow API name, record Id) are fine.
- Data records (picklist-like reference rows, type names) are data, not metadata, and are out of scope.
- Some metadata cannot be translated (list view labels, for example). Decide per project which language those use, and write it in the profile.
- **Before closing:** list every new user-visible string with its English master and translation (`references/translation-checklist.md`), and check the screen with one user of each language.

## 3. Screen flows and user-facing UI: see the `salesforce-ux` skill (hard rule)

All screen UX rules (ask once with defaults, default to the linked record, offer only choices that can succeed, pick from a list, check blocks before the first screen, step order, skipping empty screens, same-screen reactions, progress, hints, RTL, maps, testing from the real entry point) live in the `salesforce-ux` skill as rules UX-1…UX-19 with a review checklist. Load it whenever you build or review anything a user sees.

Patterns: `references/flow-patterns.md`.

## 4. Fault handling: never reach "An unhandled fault has occurred" (hard rule)

The goal is to predict every error in advance. An "unhandled fault" screen or email means the build missed a failure point, so treat it as a bug in the flow, not in the data.

**The pattern (every flow, every type):**
1. **One error variable per flow**: `varErrorMessage` (Text). It always holds the current error.
2. **Every element that can fail gets a fault connector**: Get/Create/Update/Delete Records, Action (Apex, email, quick action, any invocable). No exceptions, even for "it can't fail" lookups. A fault connector never points back at its own element.
3. **The fault connector goes first to an Assignment** that fills the variable with context, then to the shared handler:
   `varErrorMessage = "<Element_API_Name>: " & {!$Flow.FaultMessage}`
   so the message always says which step failed.
4. **Predicted, non-technical errors use the same variable.** These are cases like a Get that returned nothing, a missing parent, a wrong status or an invalid input. A Decision catches the case and an Assignment sets `varErrorMessage` from a Custom Label (with translations). Then it goes to the same handler. Don't let these surface later as a DML fault.
5. **The shared handler depends on the flow type:**
   - **Screen flow** → one **fault screen** that shows an intro Custom Label, `{!varErrorMessage}`, the flow API name and the record Id, written as identifiers with no prose. A user's screenshot alone then explains the failure.
   - **Record-triggered / autolaunched / scheduled flow** → an invocable **admin-alert action** (one open admin-alert Task per problem; see the catalog in the project profile). Pass the flow API name, the record Id (`$Record.Id`), `{!varErrorMessage}`, a category, and a **dedup key** (e.g. `<Flow_API_Name>|<Element>|<record or definition Id>`) so repeats update one Task instead of creating many. If the user's save must be blocked, follow it with a **Custom Error** element whose message comes from a Custom Label. The action's own fault connector goes to an end (or to the Custom Error), because the handler must never fault into "unhandled".
   - **Never** use a Send Email / `emailSimple` action to the admin as the handler: `emailSimple` to a User Id can fail with "0 recipients", and any fault inside a fault path still sends a Flow Error email, even when the transaction rolls back. Migrate existing email handlers to the alert action when you touch the flow.
6. **Subflows handle their own faults.** Inside the subflow, every fault-capable element follows the same pattern with its own `varErrorMessage`. The subflow exposes `varErrorMessage` as an **output** variable and never lets a fault escape. In the parent, right after the Subflow element, a Decision checks "`varErrorMessage` from the subflow is not blank" and routes to the parent's handler. The Subflow element itself gets a fault connector too, wherever Flow Builder offers one on your API version (at the version we used, it did not: the deploy failed with "faultConnector invalid at this location in type FlowSubflow", so the output Decision is the only guard).

**Review check before deploy:** count the fault-capable elements against the `<faultConnector>` tags. Each fault connector must target an Assignment that writes `varErrorMessage`. Every subflow call must be followed by an error Decision.

**Diagnosing an old "unhandled fault":** query `FlowInterviewLog` (by `FlowDeveloperName`, newest first) and its `FlowInterviewLogEntry` rows. The entry with `LogEntryType = 'Error'` names the failing element. Also check the "Flow Error" email to the flow's last modifier. Note: the failed-interview store (`FlowInterview`, Error) can be capped at about 100 rows in a sandbox; when it is full, new failures are not stored. Check the count first. Then add the missing fault path, so that error is handled from now on.

Patterns and XML: `references/flow-patterns.md`.

### 4a. Automations and business rules (hard rule)

Required-field rules and validation rules protect what *people* enter. They can block automations: for example a customer-reply flow that cannot reopen a case because "Internal Notes is required". The principle:
1. **A technical write to an automation-owned field** (a sent/dispatch flag, a timestamp, a link, a copy) **bypasses the business rules**, through the bypass condition of the rule, validator or flow (a custom permission, a context flag, or a "changed only automation-owned fields" check). Never fill a business field with a dummy value to get past a rule.
2. **An automation that changes business state** (status, reason, owner, reopen, close) **supplies predefined values that satisfy the rule** (e.g. a fixed reason or comment from a Custom Label or custom metadata), like a person would.
3. **Every automation action is documented as its own record** (Task, an integration-log record, EmailMessage), never by appending text to a case field.
4. **Automations must not collide with each other.** Before a flow writes a record in another automation's area, check what that write starts. Example: a receipt sent and logged from inside another flow's after-commit path started that flow again, and Send Email failed with a generic error. Run the second step in its own transaction (Queueable), or skip it in the other flow's entry criteria. Then retest the chain live, because unit tests often cannot reach these paths.

## 5. Flow XML rules (deploy-tested)

1. The top-level children of `<Flow>` are grouped by tag, with the groups in alphabetical tag order: `actionCalls, apiVersion, assignments, choices, customErrors, decisions, description, dynamicChoiceSets, formulas, interviewLabel, label, loops, processMetadataValues, processType, recordCreates, recordDeletes, recordLookups, recordUpdates, screens, start, status, subflows, textTemplates, variables`. Generated XML that interleaves types fails to deploy.
2. FlowLoop iterator: `assignNextValueToReference`, not `iterationVariable`.
3. All `locationX`/`locationY` ≥ 0. Start the `start` element at Y≈108 and build downward.
4. **Deploy flows inactive** (`<status>Draft</status>`). Activation is a separate, explicit step after review: set `activeVersionNumber` on the `FlowDefinition` (metadata or Tooling API) only when the project lead approves.
5. **A Draft record-triggered flow does not fire**, so DML tests won't exercise it. Test it with Flow Builder Debug (choose a record and run as the trigger would), or activate it in the sandbox with approval. Say which one you did, and never report "tested" for a Draft trigger that wasn't exercised.
6. Trigger order (`triggerOrder`) set by admins in the UI may not be in local source. Check it live.
7. `rollbackOnError` is the default. One failing component rolls back the whole deploy, so deploy risky parts separately.

## 6. Permission sets and FLS

- **A PermissionSet deploy is a full replace.** Never deploy a file that holds only the new entries, because that wipes every other permission in the set. Retrieve the PS fresh from the org, add your entries to the full file, deploy the full file.
- **Retrieve and deploy at the project's `sourceApiVersion`.** In our org we observed that at an older API version (version-specific; confirm in yours) `viewAllFields` on `objectPermissions` is dropped, which silently removes every field permission it grants. Never mix API versions between retrieve and deploy.
- Never list required fields or master-detail fields in `fieldPermissions` (deploy error). Formula and roll-up fields are read-only (`editable=false`). Least privilege: escalate ViewAllData and ModifyAllData to the project lead.
- Compare `SELECT COUNT(Id) FROM FieldPermissions WHERE Parent.Name = '<PS>'` before and after the deploy. Note that ContentVersion FLS doesn't appear in FieldPermissions.
- **New fields have no FLS, even for System Administrator.** Flows (system mode) and `$User` formulas work, but anonymous Apex fails to compile on static references and throws "Invalid field" on `sObject.put`. Grant FLS through a complete (new or freshly retrieved) permission set before running scripts or tests that touch the field.
- Some orgs reject custom Lookup fields on `User` that point to non-User objects. The workaround is a Text(18) Id field compared with `CASESAFEID()`.
- Licensed standard objects (for example some Industries objects) get access only through permission set licenses plus the matching standard permission sets; a custom permission set cannot grant them.

Recipes: `references/deploy-recipes.md`.

## 7. Deploy discipline

- `--dry-run` first, then deploy. Never use `--ignore-errors` / `--ignore-warnings`.
- Order: objects/fields → permission sets → Apex → flows (Draft) → activation after approval.
- Deploy by explicit `-m` / `-d` lists, never the whole source folder by accident. Some local files hold placeholder credentials or stale copies (auth providers, custom metadata with keys, translations). Exclude them.
- Source-format deploy of one `.object-meta.xml` deploys every field and list view in that object's folder. Use a minimal metadata-API package when you mean to change one thing.

## 7a. Translations deploy safely

- The local `translations/*.translation-meta.xml` and `objectTranslations/*` files are often stale compared with the org. Don't deploy the whole local file.
- Deploy **only the new entries** from a minimal staged metadata (mdapi) package: `package.xml` + the one translation file trimmed to the new items, `sf project deploy start --metadata-dir <dir>`. Partial translation deploys are additive. Verify the count (`ExternalStringLocalization` for labels, or a retrieve of the object translation) before and after.
- A new object and its translation file in one deploy can leave the translated object name in the default language. Redeploy the translation afterwards.
- After new labels deploy, a class that reads them may say "External string does not exist" for a minute or two. Wait before treating it as a bug.

## 7b. Callouts to external systems: Named Credential + External Credential only (hard rule)

- Every callout to an external system goes through a **Named Credential backed by an External Credential**. The secret (token, password, client secret) lives only in the External Credential: encrypted, unreadable by code or admins.
- Use the provider's current, documented API and the External Credential's native auth protocol (Basic, OAuth, JWT, custom headers). Read the provider's docs before choosing; don't stay on a legacy endpoint just because it already exists.
- **Never** keep a secret in a Custom Setting (Protected doesn't protect outside a managed package), Custom Metadata, Custom Label, a field, a static resource, Apex code, a Remote Site + hand-built auth header, or the browser (localStorage, LWC). Never put secrets or personal data in a Platform Event payload; pass record Ids.
- If users who need to trigger the callout lack principal access, don't widen access and don't move the secret: run the callout as a dedicated integration user (Platform Event + `PlatformEventSubscriberConfig`, principal permission set assigned only to that user).
- An AI agent never types, copies or reads secret values. A human enters them in Setup.
- **Exceptions** only in truly exceptional cases, after the project lead gives explicit approval. Record the approval and the reason on the ticket.

## 8. Apex essentials

- Bulkified, no SOQL/DML in loops, `with sharing` unless there's a documented reason, `WITH USER_MODE` / `Security.stripInaccessible` where the user context matters.
- New classes at the project's agreed API version. In our org a much newer version (version-specific; confirm in yours) made static SOQL fail with "No such column" on fields the user has no FLS for; test a newer version on one class before adopting it.
- One trigger per object, logic in a handler class (a `TriggerHandler` pattern: context overrides, `bypass`/`clearBypass`, max loop count), with a bypass mechanism the flows can call.
- Tests: create the full required parent chain (look up required lookups in the org first), assert outcomes rather than just coverage, `System.runAs` a user with the real permission set when the code runs in user mode. Profile names are translated for non-English users: match both names, or avoid profile-name lookups.
- If `--test-level RunSpecifiedTests` doesn't persist the classes in a given org, deploy without a test level and run `sf apex run test` separately.

## 9. Definition of done (check every item before reporting a build as finished)

- [ ] Ambiguities raised and answered, none guessed
- [ ] API names verified against the org
- [ ] Every user-visible string: English master + translations; flow texts via Custom Labels
- [ ] Reusable catalog checked (0b) and existing components used; any new reusable piece has generic inputs, Custom Labels, README, catalog row
- [ ] New UI is LWC; any Visualforce has the reason in its description
- [ ] Every screen or user-facing UI passes the `salesforce-ux` review checklist (UX-1…UX-19)
- [ ] Every fault-capable element → fault connector → Assignment to `varErrorMessage` → fault screen (screen flow) / admin-alert action with a dedup key (other flows); predicted errors use the same path; every subflow returns `varErrorMessage` and the parent checks it. Nothing can reach "unhandled fault"
- [ ] Flow XML element order and coordinates valid; deployed as Draft
- [ ] Permission sets deployed as full files at the project API version; FieldPermissions count checked
- [ ] Testing method stated honestly (Debug / activated in sandbox / not run)
- [ ] Existing automation on the object checked for overlap
- [ ] Every new or changed flow description and Apex header names the ticket key and the spec section(s)

## Sources this skill borrows from

- forcedotcom/sf-skills (official Salesforce skills): https://github.com/forcedotcom/sf-skills
- Salesforce Architects, Record-Triggered Automation decision guide: https://architect.salesforce.com/docs/architect/decision-guides/guide/record-triggered
- Trailhead, Handle Flow Errors with Fault Paths: https://trailhead.salesforce.com/content/learn/modules/flow-implementation-2/handle-flow-errors-with-fault-paths
- kevinohara80/sfdc-trigger-framework: https://github.com/kevinohara80/sfdc-trigger-framework
- jongpie/NebulaLogger (flow logging inside fault paths): https://github.com/jongpie/NebulaLogger
