---
name: omnistudio-deploy-promotion
description: "How to move OmniStudio components (OmniScript, Integration Procedure, DataMapper, FlexCard) between Salesforce orgs with sf CLI metadata API or DataPacks: runtime detection, dependency and activation order, drift, namespace/runtime migration, and per-org traps (active-record deletes, DataMapper activation, check-only limits). Links to the salesforce-env-promotion skill for the generic release process. TRIGGER when deploying, validating, retrieving, promoting, activating or deleting OmniStudio components, or choosing between metadata API and DataPacks. DO NOT TRIGGER for authoring (omnistudio-house-rules) or for non-OmniStudio metadata (salesforce-env-promotion)."
---

# OmniStudio deploy and promotion

Generic release rules (git as source of truth, one writer per org, human approval before writes, drift check, expand/contract deletes) are in the `salesforce-env-promotion` skill: follow it; this skill adds what is specific to OmniStudio. Tags: **[V]** observed in a sandbox with CLI `@salesforce/cli` 2.161 (Dec 2026), **[DOC]** vendor docs, **[NOT VERIFIED]**.

## 1. Detect the runtime first (every org, before any deploy)
```
sf project retrieve start -o <org> -m "Settings:OmniStudio"
sf data query -o <org> -q "SELECT DeveloperName,Status,UsedLicenses,TotalLicenses FROM PermissionSetLicense WHERE DeveloperName LIKE '%Omni%'"
```
- `enableStandardOmniStudioRuntime=true` + `enableOmniStudioMetadata=true` → standard runtime, metadata API route (this skill's main path). [V]
- Metadata API off, managed package runtime → DataPacks (Vlocity Build) route (section 6). [DOC]
- `-m OmniStudioSettings` fails in the CLI registry; use `Settings:OmniStudio`. [V]
- All orgs of one pipeline must have the same setting; do not mix DataPacks and metadata API in one pipeline. [DOC, secondary]
- Apex entry points stay in the `omnistudio` namespace even on the standard runtime. [V]

## 2. Metadata types and files [V]
| Component | Type | Path/suffix | fullName for `-m` |
|---|---|---|---|
| OmniScript | `OmniScript` | `omniScripts/*.os-meta.xml` | `Type_SubType_Language_Version` |
| Integration Procedure | `OmniIntegrationProcedure` | `omniIntegrationProcedures/*.oip-meta.xml` | same pattern |
| DataMapper | `OmniDataTransform` | `omniDataTransforms/*.rpt-meta.xml` | `Name_Version` (list with `sf org list metadata -m OmniDataTransform`) |
| FlexCard | `OmniUiCard` | `omniUiCard/*.ouc-meta.xml` | not exercised [NOT VERIFIED] |
Other types in the registry: `OmniInteractionConfig`, `OmniInteractionAccessConfig`, `OmniSupervisorConfig`, tracking types.

## 3. Order and activation (standard runtime, metadata API)
1. DataMappers, then Integration Procedures, then OmniScripts, then FlexCards, then custom LWCs, then permission sets / guest sharing rules, then site publish.
2. A dependent OmniScript fails with "Couldn't find dependent components" unless the Integration Procedure already exists in the target and is **active**. Consequence: the first deploy of a fresh chain cannot be validated in one check-only run; deploy dependencies first (inactive is not enough), then validate/deploy the dependents. [V]
3. Activation by metadata: the top-level `isActive` of the `.os`/`.oip` file is honoured. [V]
4. A DataMapper's `<active>true</active>` in the file is **not** honoured; activate afterwards by DML on `OmniDataTransform` (`IsActive=true`) and verify by query. [V]
5. Verify after every deploy: `SELECT Name,Type,SubType,Language,VersionNumber,IsActive,OmniProcessType FROM OmniProcess` and the same for `OmniDataTransform`. One active version per Type/SubType/Language.

## 4. Deleting and replacing [V]
- An active OmniScript or Integration Procedure cannot be updated or deleted: first set `IsActive=false` on `OmniProcess`, then deploy the destructive change. A DataMapper can be deleted while active.
- Prefer expand/contract: deploy version N+1, activate, then retire N later (same as salesforce-env-promotion).
- Destructive deploy form: `sf project deploy start -o <org> --manifest empty-package.xml --post-destructive-changes destructiveChanges.xml`.

## 5. CLI traps seen [V]
- New source files need their `-meta.xml` (Apex) or the deploy says "No source-backed components".
- Source tracking sandboxes report `Conflict` on a second deploy of retrieved Experience bundles: use `--ignore-conflicts` (and review what you overwrite).
- Retrieved Experience site config may contain keys that the deploy rejects (`geoBotsAllowed`): remove them.
- New Experience sites start `UnderConstruction` with authenticated-only access; public access is a deliberate change (`AUTHENTICATED_WITH_PUBLIC_ACCESS_ENABLED`), then publish.
- A site cannot be deleted by metadata API; deactivate it and delete in Setup (human step).
- Per component, do not deploy a whole project directory: name the directories/members explicitly.
- Permission set deploy is full replace: retrieve the current one, diff, then deploy (see `salesforce-env-promotion` and the team's permission-set rules).

## 6. DataPacks route (managed runtime or metadata API off) [DOC]
Vlocity Build (`packExport`, `packDeploy`, `packRetry`, `packContinue`, `packGetDiffs`; YAML job file; `activate` option). Activation is a separate step on the managed path. Not exercised here: [NOT VERIFIED] commands, versions and failure modes.

## 7. Migrating from managed runtime to standard [DOC, not exercised]
Only with the vendor Migration Assistant (CLI plugin `@salesforce/plugin-omnistudio-migration-tool`), after contacting vendor support, assess → migrate → validate in a dev sandbox, then test sandbox, then production. Never uninstall the package. Once the managed runtime setting is disabled the org is locked to the standard runtime. Custom LWCs may need a "standard runtime compatible" redeploy. Namespace references in components must be scrubbed on promotion (managed names differ from standard names). [NOT VERIFIED] end to end.

## 8. Drift
- Retrieve OmniScript/IP/DataMapper from the target and diff against the pinned commit before deploying; the designer in a higher org can edit components in place. Source-tracking behaviour for these types: [NOT VERIFIED].
- Retrieve output includes generated ids and timestamps; normalise before diffing or compare element names and property JSON only.

## 9. Pre-promotion checklist
- Runtime flags identical in source and target. Permission set licences exist in the target for the running users.
- Dependency order planned; IP active in target before dependent OmniScripts are validated.
- Guest permission set/sharing rule deployed separately and reviewed (omnistudio-guest-security-checklist).
- Site re-published after deploy; user-type walkthrough done.
- Post-deploy active-version query saved in the release log.
