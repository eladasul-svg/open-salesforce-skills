# Flow patterns

## Fault handling skeleton

Variable (one per flow; in a subflow also `isOutput=true`):

```xml
<variables>
    <name>varErrorMessage</name>
    <dataType>String</dataType>
    <isCollection>false</isCollection>
    <isInput>false</isInput>
    <isOutput>true</isOutput>
</variables>
```

Each fault-capable element → its own Assignment → shared handler:

```xml
<!-- on the element -->
<faultConnector>
    <targetReference>Set_Error_Create_Visit</targetReference>
</faultConnector>

<assignments>
    <name>Set_Error_Create_Visit</name>
    <label>Set Error: Create Visit</label>
    <locationX>400</locationX>
    <locationY>500</locationY>
    <assignmentItems>
        <assignToReference>varErrorMessage</assignToReference>
        <operator>Assign</operator>
        <value>
            <elementReference>fxErrorCreateVisit</elementReference>
        </value>
    </assignmentItems>
    <connector>
        <targetReference>Fault_Screen</targetReference>  <!-- or the admin-alert action in non-screen flows -->
    </connector>
</assignments>

<formulas>
    <name>fxErrorCreateVisit</name>
    <dataType>String</dataType>
    <expression>"Create_Visit: " &amp; {!$Flow.FaultMessage}</expression>
</formulas>
```

Predicted error (Get returned nothing): Decision `Is_Task_Found` → "Not found" outcome → Assignment `varErrorMessage = {!$Label.Error_Task_Not_Found}` → same handler.

### Screen flow handler

Custom Label `Flow_Fault_Intro`: English "The action could not be completed. Send this screen to your system administrator." / second language: your translation of the same sentence

```xml
<screens>
    <name>Fault_Screen</name>
    <label>Fault Screen</label>
    <locationX>50</locationX>
    <locationY>800</locationY>
    <allowBack>false</allowBack>
    <allowFinish>true</allowFinish>
    <allowPause>false</allowPause>
    <fields>
        <name>Fault_Details</name>
        <fieldText>&lt;p&gt;&lt;b&gt;{!$Label.Flow_Fault_Intro}&lt;/b&gt;&lt;/p&gt;&lt;p&gt;{!varErrorMessage}&lt;/p&gt;&lt;p style=&quot;color:#706e6b&quot;&gt;Create_Visit_From_Task · {!recordId}&lt;/p&gt;</fieldText>
        <fieldType>DisplayText</fieldType>
    </fields>
    <showFooter>true</showFooter>
    <showHeader>true</showHeader>
</screens>
```

### Non-screen flow handler

`Admin_Alert_Fault` = Apex action an admin-alert Apex action (example name `AdminAlertService`, label "Create Admin Alert Task"). Never `emailSimple` to the admin; see SKILL.md §4:

```xml
<actionCalls>
    <name>Admin_Alert_Fault</name>
    <actionName>AdminAlertService</actionName>
    <actionType>apex</actionType>
    <faultConnector><targetReference>End_After_Alert_Fault</targetReference></faultConnector>
    <flowTransactionModel>CurrentTransaction</flowTransactionModel>
    <inputParameters><name>category</name><value><stringValue>Other</stringValue></value></inputParameters>
    <inputParameters><name>dedupKey</name><value><elementReference>fxDedupKey</elementReference></value></inputParameters>
    <inputParameters><name>message</name><value><elementReference>varErrorMessage</elementReference></value></inputParameters>
    <inputParameters><name>reasonCode</name><value><stringValue>FlowFault</stringValue></value></inputParameters>
    <inputParameters><name>relatedRecordId</name><value><elementReference>$Record.Id</elementReference></value></inputParameters>
    <inputParameters><name>source</name><value><stringValue>Flow</stringValue></value></inputParameters>
    <inputParameters><name>sourceDetail</name><value><stringValue>My_Flow_API_Name</stringValue></value></inputParameters>
</actionCalls>
```

- `category` must be an active value of `Task.Alert_Category__c`; `source` an active value of `Task.Alert_Source__c` (Apex / Flow / Integration).
- `fxDedupKey` = `"<Flow_API_Name>|<Element>|" & {!$Record.Id}` (or the definition Id when the problem is configuration): while an open Task with the key exists it is updated (Escalation Count + 1), not duplicated.
- `relatedRecordId` must be on an object that allows activities; otherwise leave it out and put the Id in the message.
- Its fault connector goes to an end (`End_After_Alert_Fault`), or to the Custom Error when the save must be blocked. The handler itself never faults into "unhandled".

### Subflow contract

- The subflow handles all its own faults with the same pattern and returns `varErrorMessage` as output. It never lets a fault escape.
- In the parent, Subflow element → output `varErrorMessage` mapped to `varSubflowError` → Decision `Has_Subflow_Error` (`varSubflowError` is not blank) → Assignment `varErrorMessage = varSubflowError` → handler.

### Review check

- Number of `<faultConnector>` = number of recordCreates + recordUpdates + recordLookups + recordDeletes + actionCalls (+ subflows wherever the API version allows it on the Subflow element).
- Every fault target is an Assignment that writes `varErrorMessage`.
- Every `<subflows>` is followed by an error Decision.

## One date-time + duration (instead of start/end)

Screen inputs:
- `Visit_Start` — DateTime input, label `{!$Label.Visit_Start_Label}`, default e.g. `{!$Flow.CurrentDateTime}` rounded, or empty and required
- `Duration_Minutes` — Number input, scale 0, default **30**, label `{!$Label.Duration_Minutes_Label}`, validation `{!Duration_Minutes} > 0`

Formula:

```xml
<formulas>
    <name>Visit_End</name>
    <dataType>DateTime</dataType>
    <expression>{!Visit_Start} + ({!Duration_Minutes} / 1440)</expression>
</formulas>
```

Write `Visit_Start` and `Visit_End` to the record's start and end fields. The user types one moment and, at most, changes one number.

Optional addition: also write the error to a log (Nebula Logger `Add Log Entry` + `Save Log`) next to the alert.

## Diagnosing a past failure

```sql
SELECT Id, FlowDeveloperName, FlowVersionNumber, InterviewStatus, CreatedDate
FROM FlowInterviewLog
WHERE FlowDeveloperName = 'Create_Visit'
ORDER BY CreatedDate DESC LIMIT 10

SELECT LogEntryType, ElementApiName, ElementLabel, Info, CreatedDate
FROM FlowInterviewLogEntry
WHERE FlowInterviewLogId = '<id>'
ORDER BY CreatedDate
```

Describe both objects first (`sf sobject describe -s FlowInterviewLogEntry`), because the field set varies by release, and the org may need flow interview logging turned on.
