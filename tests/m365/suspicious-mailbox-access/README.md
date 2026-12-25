# m365/suspicious-mailbox-access

**All data is synthetic.**

## Detection logic
MailItemsAccessed where UserId != MailboxOwnerUPN and ClientIP outside 198.51.100.0/24 (assumed corporate range).

## Known blind spots
Owner-account takeover, insiders on the corporate network, app-only Graph access. Throttled/aggregated MailItemsAccessed can hide activity.

## Schema confidence
- Checked against: Purview Exchange audit properties example; Management Activity API common schema and record types
- NOT verified: LogonType numeric meanings, Folders content beyond the Microsoft example. Docs disagree on ResultStatus ('Success' in the Purview example, 'Succeeded' in the common schema): do not filter on it.

## References
- https://learn.microsoft.com/en-us/purview/audit-log-exchange-properties
- https://learn.microsoft.com/en-us/office/office-365-management-api/office-365-management-activity-api-schema
