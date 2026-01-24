# Chat Operations

API for sending 1:1 chat messages to users in Microsoft Teams.

## Available Functions

### send_chat_message(user_email, message) -> str

Send a direct chat message to any user in your organization.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `user_email` | string | Yes | Recipient's email address |
| `message` | string | Yes | Message content to send |

**Returns:**
```python
"Message sent to john.doe@company.com"
```

**Example Usage:**
```python
# Send a simple message
result = await send_chat_message(
    user_email="john.doe@company.com",
    message="Hi John, can we discuss the project?"
)
print(result)
# Output: Message sent to john.doe@company.com
```

**Microsoft Graph API Details:**
- Endpoint (Create Chat): `POST /chats`
- Endpoint (Send Message): `POST /chats/{chat-id}/messages`
- Required Permission: `Chat.ReadWrite` (delegated, no admin consent needed)

**Notes:**
- Creates a new 1:1 chat if one doesn't exist with the recipient
- If a chat already exists, the message is sent to the existing chat
- Message appears in recipient's Teams chat immediately
- Supports plain text only (no HTML/markdown formatting)
- The sender must be in the same organization as the recipient

---

## Common Patterns

### Send a quick follow-up message
```python
result = await send_chat_message(
    user_email="manager@company.com",
    message="Just finished the report, please review when you have time."
)
```

### Send meeting reminder
```python
result = await send_chat_message(
    user_email="colleague@company.com",
    message="Reminder: Our 1:1 meeting starts in 15 minutes. See you there!"
)
```

### Send a link or reference
```python
result = await send_chat_message(
    user_email="team.member@company.com",
    message="Here's the document we discussed: https://sharepoint.com/doc/123"
)
```

---

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| `GRAPH_ACCESS_TOKEN not set` | Missing token | Set token in `.env` file |
| `401 Unauthorized` | Token expired | Get fresh token from Graph Explorer |
| `403 Forbidden` | Missing `Chat.ReadWrite` permission | Request permission in Azure AD |
| `404 Not Found` | User email doesn't exist | Verify email address is correct |

---

## Field Reference

### Response Object

| Field | Type | Description |
|-------|------|-------------|
| Result | string | Confirmation message with recipient email |

---

## Tips for Best Practices

1. **Keep messages concise**: Teams chat is meant for quick communication
   ```python
   # Good - short and clear
   message = "Quick question: Is the meeting still at 3pm?"

   # Avoid - too long for chat
   message = "I wanted to reach out to discuss several items..."
   ```

2. **Use for urgent communication**: Chat gets faster responses than email
   ```python
   message = "URGENT: Client needs response within the hour"
   ```

3. **Include context**: Help recipient understand immediately
   ```python
   # Good - includes context
   message = "Re: Q4 Budget - I've updated the spreadsheet, please review."
   ```
