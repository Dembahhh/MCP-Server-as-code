# Outlook Operations

API for accessing and managing emails in Microsoft Outlook/Exchange.

## Available Functions

### get_unread_emails() -> list[dict]

Fetch unread emails from the user's Outlook inbox.

**Parameters:** None

**Returns:**
```python
[
    {
        "id": "message_id_string",
        "subject": "Meeting tomorrow",
        "from": {
            "emailAddress": {
                "name": "John Doe",
                "address": "john@example.com"
            }
        },
        "receivedDateTime": "2025-11-24T14:30:00Z",
        "bodyPreview": "Hi team, reminder about tomorrow's meeting...",
        "isRead": false,
        "hasAttachments": false,
        "importance": "normal"
    },
    # ... more emails (up to 10)
]
```

**Example Usage:**
```python
from m365.outlook import get_unread_emails

# Fetch unread emails
emails = await get_unread_emails()

print(f"You have {len(emails)} unread emails\n")

# Display urgent emails
urgent = [e for e in emails if e['importance'] == 'high']

for email in urgent:
    print(f"URGENT: {email['subject']}")
    print(f"From: {email['from']['emailAddress']['name']}")
    print(f"Preview: {email['bodyPreview'][:100]}...")
    print()
```

**Microsoft Graph API Details:**
- Endpoint: `GET /me/messages?$filter=isRead eq false&$top=10`
- Required Permission: `Mail.Read`, `Mail.ReadWrite`
- Limit: Returns up to 10 most recent unread emails
- Sort: Newest first (by receivedDateTime)

**Notes:**
- Only returns emails from the user's mailbox (not shared mailboxes)
- Limited to 10 emails to reduce token usage
- Increase limit by modifying the `$top` parameter in server.py
- Body content is truncated to preview (first ~200 chars)

---

## Common Patterns

### Count unread emails by sender
```python
emails = await get_unread_emails()

# Group by sender
from collections import Counter
senders = [e['from']['emailAddress']['address'] for e in emails]
sender_counts = Counter(senders)

print("Unread emails by sender:")
for sender, count in sender_counts.most_common():
    print(f"{sender}: {count} emails")
```

### Filter emails by subject keyword
```python
emails = await get_unread_emails()

# Find emails about "invoice"
invoice_emails = [
    e for e in emails
    if 'invoice' in e['subject'].lower()
]

print(f"Found {len(invoice_emails)} emails about invoices")
for email in invoice_emails:
    print(f"- {email['subject']} from {email['from']['emailAddress']['name']}")
```

### Check for emails with attachments
```python
emails = await get_unread_emails()

with_attachments = [e for e in emails if e['hasAttachments']]

print(f"{len(with_attachments)} unread emails have attachments:")
for email in with_attachments:
    print(f"- {email['subject']}")
```

### Process emails received today
```python
emails = await get_unread_emails()

from datetime import datetime, timezone

today = datetime.now(timezone.utc).date()

today_emails = [
    e for e in emails
    if datetime.fromisoformat(e['receivedDateTime'].replace('Z', '+00:00')).date() == today
]

print(f"Emails received today: {len(today_emails)}")
```

### Generate email summary
```python
emails = await get_unread_emails()

# Create a concise summary
summary = {
    "total_unread": len(emails),
    "urgent": len([e for e in emails if e['importance'] == 'high']),
    "with_attachments": len([e for e in emails if e['hasAttachments']]),
    "top_senders": list(set([
        e['from']['emailAddress']['name']
        for e in emails[:5]
    ]))
}

print(f"Inbox Summary:")
print(f"Total unread: {summary['total_unread']}")
print(f"Urgent: {summary['urgent']}")
print(f"With attachments: {summary['with_attachments']}")
print(f"Recent senders: {', '.join(summary['top_senders'])}")
```

## Field Reference

### Email Object Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique message identifier |
| `subject` | string | Email subject line |
| `from` | object | Sender information |
| `from.emailAddress.name` | string | Sender display name |
| `from.emailAddress.address` | string | Sender email address |
| `receivedDateTime` | string | ISO 8601 timestamp (UTC) |
| `bodyPreview` | string | First ~200 chars of email body |
| `isRead` | boolean | Always `false` (filtered for unread) |
| `hasAttachments` | boolean | Whether email has attachments |
| `importance` | string | `"low"`, `"normal"`, or `"high"` |

## Tips for Token Efficiency

When working with email data in code execution mode:

1. **Process locally**: Filter and summarize before returning to Claude
   ```python
   # Good - only return summary
   summary = {"count": len(emails), "urgent": urgent_count}
   ```

2. **Avoid returning full email bodies**: Use `bodyPreview` instead
   ```python
   # Good - short preview
   return [{"subject": e["subject"], "preview": e["bodyPreview"][:50]}]
   ```

3. **Limit results**: Process only what you need
   ```python
   # Process first 5 urgent emails only
   urgent = [e for e in emails if e['importance'] == 'high'][:5]
   ```
