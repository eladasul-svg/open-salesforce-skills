---
name: salesforce-mulesoft-integration
description: "Design rules and traps for the Salesforce side of an API-led MuleSoft integration: contract-first interfaces, outbound callouts through Named + External Credentials with mutual TLS, running callouts as a dedicated integration user (platform event router), an outbox queue with per-channel configuration, inbound calls through External Client Apps and invocable REST, per-org secrets and certificate inventory. TRIGGER when designing, building, reviewing or promoting any Salesforce <-> MuleSoft (or similar middleware) interface, a callout queue, an integration user, or an inbound REST endpoint. DO NOT TRIGGER to write Mule applications themselves (flows, DataWeave, API Manager policies): use MuleSoft's own skills for that."
---

# Salesforce <-> MuleSoft integration: the Salesforce side

Scope: the seam between Salesforce and a middleware layer. How to write the Mule application is out of scope: MuleSoft publishes official skills for that (see "Where else to look"). Credential mechanics and metadata generation: your generator skills for Named Credentials and External Client Apps. This skill holds the design rules and the traps we hit. Treat the Mule-side statements as the other team's to confirm.

Project facts (org aliases, channel names, owners of each side, certificate dates) go in `references/project-profile.template.md`.

## 1. Contract first (hard rule)

One short contract document per interface, agreed with the team that owns the other side before either side builds. Use `references/contract-template.md`. It states direction, trigger, auth, payload (identifiers or values), error semantics, retry, owner of each side, and a status ("proposal" until the other team confirms in writing). A field list copied from a spec is not a contract; error behaviour is the part that goes wrong.

## 2. Direction rules

1. **Salesforce does not call a third party directly when a System API exists.** The middleware owns third-party credentials, headers and token exchange and returns the response body as is. Salesforce maps the response. Credentials for the third party never enter Salesforce.
2. **Identifiers, not data, in outbound payloads where possible.** The middleware reads current values itself, so a queued message never goes stale and personal data is not stored in queue rows or event payloads.
3. **Inbound calls go through Salesforce services, not raw DML**, whenever business checks exist (opt-out, do-not-contact, sending hours, duplicate rules). Expose an invocable Apex action via the standard invocable REST endpoint (`/actions/custom/apex/<Class>`) or a purpose-built REST resource, so the middleware cannot bypass the checks. State the batch limit (the standard endpoint accepts up to 200 inputs per call).
4. **One entry point per direction.** No per-feature endpoints with their own bodies; use a channel configuration (section 5).

## 3. Outbound plumbing

- Every callout uses a **Named Credential backed by an External Credential** (see `salesforce-implementer` section on callouts). The secret and the client certificate for mutual TLS live in the External Credential and the certificate store; never in code, custom settings, custom metadata, labels or git. An AI agent never types, reads or prints them: a human enters them in Setup.
- Per-org checklist (each org has its own copy; certificates are never in the repo): External Credential principal, client certificate, Named Credential, the permission set that grants the principal, the permission set license for the integration user, the remote endpoint, a verification callout. See `references/credential-checklist.md`.
- The External Credential status often shows `Unknown` for custom protocols. That is normal; verify with one read-only callout, and never log request headers or body.
- Keep an inventory of certificate expiry dates and calendar them. The same certificate often lives in the middleware environments too; an expiry is an outage nobody sees coming.

## 4. Run-as design: who is the running user of the callout

Trap: a callout needs the running user to have the External Credential principal **and** read access to `UserExternalCredential`. A standard integration user license cannot hold that; the user needs the **API Integration** permission set license. Never hand the principal to ordinary users.

Pattern:
1. Business automation publishes a **platform event** (publish after commit) carrying only identifiers.
2. A subscriber configured with `PlatformEventSubscriberConfig` runs as the dedicated integration user and performs the callout.
3. The principal permission set is assigned **directly to that one user**, not through a permission set group that also holds users without the license (the assignment fails).
4. A **kill switch** in custom metadata turns the router off; a **scanner** (scheduled) picks up rows the event path missed.
5. License-bound permissions fail the deploy ("user license doesn't allow"): put them in a separate permission set for the integration user.

## 5. Outbox queue and channel configuration

For anything that must survive an outage or be retried:
- A queue object (example name `Integration_Queue__c`) with statuses `New`, `In Progress`, `Resolved`, `Retry Failed`, `Canceled`, a correlation key that merges duplicate rows for the same business event, attempt counter and last error. Payload = identifiers only.
- A configuration object (custom metadata, example `Integration_Channel__mdt`) per channel: mode (`Off` / `Middleware`), Named Credential, path, batch size, retry minutes, maximum attempts, handler class. `Off` means rows wait, nothing is lost.
- A scheduler (for example every 15 minutes) that processes rows per channel, and handlers behind a single interface.
- Everything that changes state records its own row (see `salesforce-implementer` section 4a); fault paths go to the admin-alert action, not to email.

## 6. Inbound plumbing

- The middleware authenticates with an **External Client App** (client-credentials flow) whose run-as user is the integration user. Deploy traps: the OAuth policy takes a permission set, not a permission set group (use a marker permission set); the global OAuth settings file is needed without a consumer key; the policy deploy fails while the group is still updating; the consumer key and secret are generated by Salesforce and handed over by a human, never read or printed by an agent (verify by hash if you must).
- REST resources: always return HTTP 200 with an explicit status field for business answers, and a safe default on any non-OK path (for example `isOpen=false`). Access through permission-set class access. Use `without sharing` only with a written reason (configuration data, not user data).
- Ask the middleware team whether the API gateway also requires client id/secret headers in addition to mutual TLS; it is a policy choice you must not guess.

## 7. Testing

- `HttpCalloutMock` for every callout; test the router with a test hook that bypasses the platform-event subscriber.
- Bulk test the queue with 200 rows; test `Off` mode, retry and maximum attempts, duplicate merge by correlation key.
- Callout-capable code runs in tests only with mocks; verify the real callout once per org with the read-only verification call.

## 8. Promotion and per-org secrets

- Keep a per-org secrets inventory (what exists, owner, rotation date) outside git; each wave records the rows it changed.
- Legacy Named Credentials with password protocols are not brought to higher environments; rebuild on the External Credential.
- Hand-made objects in a QA org that are not in git are drift: report them (see `salesforce-env-promotion`).
- An integration user missing in the target means the dependent configuration is held, not shipped half-way.

## 9. Definition of done

- [ ] Contract exists, status confirmed by the other team
- [ ] Callout through Named + External Credential; no secret anywhere an agent could read
- [ ] Integration user with the right license; principal permission set assigned directly
- [ ] Platform-event router + kill switch + scanner (or a reason why not)
- [ ] Payload carries identifiers; business checks stay in Salesforce services
- [ ] Queue with correlation key, retry limits and `Off` mode
- [ ] Mock tests, bulk test, one real verification per org
- [ ] Certificate expiry inventoried; per-org checklist completed

## Where else to look

- MuleSoft's official skills for building Mule applications and API Manager policies (published by MuleSoft; check the licence of any repository before reusing its text). Start at the MuleSoft documentation page for "Vibes skills".
- Your Named Credential / External Client App generator skills for the XML.
- `salesforce-implementer` (callout rule, fault paths) and `salesforce-env-promotion` (per-org steps).
