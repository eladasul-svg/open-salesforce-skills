# Command cookbook (placeholders: <org>, <Type>, <SubType>, <Name>)

```
# retrieve
sf project retrieve start -o <org> -m "Settings:OmniStudio"
sf org list metadata -o <org> -m OmniScript
sf project retrieve start -o <org> -m "OmniScript:<Type>_<SubType>_English_1"
sf project retrieve start -o <org> -m "OmniDataTransform:<Name>_1"

# deploy in dependency order (explicit directories)
sf project deploy start -o <org> -d force-app/main/default/omniDataTransforms -d force-app/main/default/omniIntegrationProcedures --wait 10
sf project deploy start -o <org> -d force-app/main/default/omniScripts --wait 10

# activate a DataMapper (file flag is ignored)
sf data update record -o <org> -s OmniDataTransform -i <id> -v "IsActive=true"

# verify
sf data query -o <org> -q "SELECT Name,Type,SubType,Language,VersionNumber,IsActive,OmniProcessType FROM OmniProcess"

# run an Integration Procedure / DataMapper from anonymous Apex
Object r = omnistudio.IntegrationProcedureService.runIntegrationService('<Type>_<SubType>', new Map<String,Object>(), new Map<String,Object>());
Object d = omnistudio.DRGlobal.process(new Map<String,Object>(), '<Name>');

# delete: deactivate first
sf data update record -o <org> -s OmniProcess -i <id> -v "IsActive=false"
sf project deploy start -o <org> --manifest empty-package.xml --post-destructive-changes destructiveChanges.xml
```
Errors and meaning: `Couldn't find dependent components {...}` = dependency missing or inactive; `You can't update or delete an active Omniscript record` = deactivate first.
