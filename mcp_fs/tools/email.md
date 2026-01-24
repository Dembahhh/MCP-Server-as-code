# Email Operations

API for sending emails via Microsoft Outlook.

## Available Functions

### send_email(to, subject, body, is_html) -> str

Send an email to any recipient via Outlook.

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `to` | string | Yes | - | Recipient's email address |
| `subject` | string | Yes | - | Email subject line |
| `body` | string | Yes | - | Email body content |
| `is_html` | boolean | No | False | Whether body contains HTML |

**Returns:**
```python
"Email sent to jane.smith@company.com"
```

**Example Usage:**
```python
# Send a simple text email
result = await send_email(
    to="jane.smith@company.com",
    subject="Meeting Follow-up",
    body="Hi Jane,\n\nThanks for the meeting today. I'll send the proposal by Friday.\n\nBest regards"
)
print(result)
# Output: Email sent to jane.smith@company.com

# Send an HTML email
result = await send_email(
    to="team@company.com",
    subject="Weekly Update",
    body="<h1>Weekly Update</h1><p>Here are the highlights:</p><ul><li>Project on track</li><li>New feature deployed</li></ul>",
    is_html=True
)
print(result)
```

**Microsoft Graph API Details:**
- Endpoint: `POST /me/sendMail`
- Required Permission: `Mail.Send` (delegated, no admin consent needed)

**Notes:**
- Email is sent immediately (not saved as draft)
- A copy is saved in your Sent Items folder
- Supports both internal and external recipients
- For HTML emails, set `is_html=True`
- Plain text emails preserve line breaks with `\n`

---

## Common Patterns

### Send a quick update
```python
result = await send_email(
    to="manager@company.com",
    subject="Project Status Update",
    body="Hi,\n\nThe project is on track. All milestones completed.\n\nRegards"
)
```

### Send formatted HTML email
```python
html_body = """
<html>
<body>
    <h2>Monthly Report - November 2025</h2>
    <p>Key highlights:</p>
    <ul>
        <li>Revenue: $1.2M (+15%)</li>
        <li>New customers: 45</li>
        <li>Support tickets resolved: 234</li>
    </ul>
    <p>See attached for full details.</p>
</body>
</html>
"""

result = await send_email(
    to="executives@company.com",
    subject="Monthly Report - November 2025",
    body=html_body,
    is_html=True
)
```

### Send meeting notes
```python
notes = """Hi Team,

Here are the notes from today's meeting:

1. Action Items:
   - John: Complete API documentation by Friday
   - Sarah: Review budget proposal
   - Mike: Schedule client demo

2. Decisions Made:
   - Go with Option B for the new feature
   - Delay launch by one week

3. Next Meeting: December 1st, 2pm

Thanks,
Your Name
"""

result = await send_email(
    to="team@company.com",
    subject="Meeting Notes - Project Kickoff",
    body=notes
)
```

### Send follow-up after task completion
```python
result = await send_email(
    to="client@external.com",
    subject="Document Ready for Review",
    body="Hi,\n\nThe requested document is now ready for your review. Please find it in the shared folder.\n\nLet me know if you have any questions.\n\nBest regards"
)
```

### Send reminder email
```python
result = await send_email(
    to="team.member@company.com",
    subject="Reminder: Report Due Tomorrow",
    body="Hi,\n\nJust a friendly reminder that the quarterly report is due tomorrow.\n\nPlease let me know if you need any help.\n\nThanks"
)
```

---

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| `GRAPH_ACCESS_TOKEN not set` | Missing token | Set token in `.env` file |
| `401 Unauthorized` | Token expired | Get fresh token from Graph Explorer |
| `403 Forbidden` | Missing `Mail.Send` permission | Request permission in Azure AD |
| `400 Bad Request` | Invalid email address | Verify recipient email format |
| `550 Relay denied` | External email blocked | Check organization email policies |

---

## Field Reference

### Response Object

| Field | Type | Description |
|-------|------|-------------|
| Result | string | Confirmation with recipient email |

### Email Properties

| Property | Description |
|----------|-------------|
| Sender | Your email address (automatic) |
| To | Single recipient |
| Subject | Email subject line |
| Body | Text or HTML content |
| ContentType | "Text" or "HTML" |

---

## HTML Email Tips

1. **Keep HTML simple**: Not all email clients support complex HTML
   ```python
   # Good - simple HTML
   body = "<p>Hello,</p><p>Your report is ready.</p>"

   # Avoid - complex CSS
   body = "<div style='complex-styles'>..."
   ```

2. **Use inline styles**: External CSS doesn't work in email
   ```python
   # Good - inline styles
   body = "<p style='color: blue;'>Important text</p>"
   ```

3. **Test plain text fallback**: Some recipients may not see HTML
   ```python
   # Consider sending plain text version
   body = "Your report is ready.\n\nClick here: https://..."
   ```

---

## Best Practices

1. **Clear subject lines**: Be specific about the email purpose
   ```python
   # Good
   subject = "Action Required: Review Q4 Budget by Friday"

   # Less effective
   subject = "Quick question"
   ```

2. **Keep emails concise**: Respect recipient's time
   ```python
   # Good - to the point
   body = "Hi,\n\nThe file is ready: [link]\n\nThanks"
   ```

3. **Use appropriate tone**: Match formality to recipient
   ```python
   # Internal team
   body = "Hey team, quick update..."

   # External client
   body = "Dear Mr. Smith,\n\nI hope this email finds you well..."
   ```

4. **Proofread before sending**: Emails are immediate and permanent
   ```python
   # Double-check recipient, subject, and body before calling send_email
   ```
