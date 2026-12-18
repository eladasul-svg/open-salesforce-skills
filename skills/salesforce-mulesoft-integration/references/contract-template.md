# Interface contract (one per interface)

| Field | Value |
|---|---|
| Name and id | |
| Direction (Salesforce -> middleware / middleware -> Salesforce / both) | |
| Owner, Salesforce side | |
| Owner, middleware side | |
| Status | proposal / confirmed by <owner> on <date> |
| Trigger (event, schedule, user action) | |
| Authentication (protocol, who holds credentials, run-as user) | |
| Endpoint and method; batch limit | |
| Request payload (fields; identifiers vs values; personal data? yes/no) | |
| Response payload and meaning of each field | |
| Error semantics (HTTP codes, business errors, timeouts) | |
| Retry and idempotency (correlation key, maximum attempts) | |
| What happens when the interface is off | |
| Monitoring and who is alerted | |
| Test data and test environment | |
| Change process (who must agree before the contract changes) | |
