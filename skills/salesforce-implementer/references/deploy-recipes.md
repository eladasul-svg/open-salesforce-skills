# Deploy recipes

Replace `<org>` with the project's sandbox alias. Never production from a build session.

## Permission set: add entries safely

```bash
sf data query -o <org> -q "SELECT COUNT(Id) FROM FieldPermissions WHERE Parent.Name='<PS>'"
sf project retrieve start -o <org> -m "PermissionSet:<PS>" --api-version <sourceApiVersion>
# edit the FULL retrieved file: add fieldPermissions / objectPermissions entries
sf project deploy start -o <org> -m "PermissionSet:<PS>" --api-version <sourceApiVersion> --dry-run
sf project deploy start -o <org> -m "PermissionSet:<PS>" --api-version <sourceApiVersion>
sf data query -o <org> -q "SELECT COUNT(Id) FROM FieldPermissions WHERE Parent.Name='<PS>'"
```

The count must not go down. If it does, find what was lost: SetupAuditTrail (`Action LIKE 'PermSet%'`) and a diff against the retrieved file. Restore missing rows with `sf data create record` on FieldPermissions. Re-grants through View All Fields are not written to the audit trail.

For brand-new fields used by scripts or tests, a new small permission set that only grants them is also fine, because it doesn't replace anything.

## Partial translation deploy (mdapi)

```
stage/
  package.xml               # types: CustomObjectTranslation <Obj>-<lang>  and/or  Translations <lang>
  objectTranslations/<Obj>-<lang>.objectTranslation   # only the new fields / sections / validation messages
  translations/<lang>.translation                     # only the new customLabels / quickActions
```

```bash
sf project deploy start -o <org> --metadata-dir stage --dry-run
sf project deploy start -o <org> --metadata-dir stage
```

Note the mdapi file names: no `-meta.xml` suffix. Then copy the same entries into the local source files, so the repo catches up.

## Flow activation (only after the project lead approves)

Deploy with `<status>Draft</status>`. To activate a specific version, deploy a FlowDefinition:

```xml
<!-- flowDefinitions/Create_Visit.flowDefinition-meta.xml -->
<FlowDefinition xmlns="http://soap.sforce.com/2006/04/metadata">
    <activeVersionNumber>3</activeVersionNumber>
</FlowDefinition>
```

Or use the Tooling API: `FlowDefinition` `Metadata.activeVersionNumber`. To find the version: `SELECT ActiveVersion.VersionNumber, LatestVersion.VersionNumber FROM FlowDefinition WHERE DeveloperName='Create_Visit'` (Tooling). Setting `0` deactivates.

Activate sub-flows before their parents, and check that every sub-flow is valid first (see the `salesforce-env-promotion` skill).

## Checking live flow state

```bash
sf data query -o <org> --use-tooling-api -q "SELECT DeveloperName, ActiveVersion.VersionNumber, LatestVersion.VersionNumber FROM FlowDefinition WHERE DeveloperName LIKE 'Case_Task%'"
```
