# Microsoft Teams Operations

API for interacting with Microsoft Teams channels and messages.

## Available Functions

### send_teams_message(channel_id: str, message: str) -> dict

Send a message to a Microsoft Teams channel.

**Parameters:**
- `channel_id` (str, required): Teams channel identifier in format `"team_id/channels/channel_id"`
  - Example: `"a1b2c3d4/channels/e5f6g7h8"`
- `message` (str, required): Message content to send
  - Length: 1-5000 characters
  - Supports plain text

**Returns:**
```python
{
    "id": "message_id_string",
    "status": "sent"
}
```

**Raises:**
- `ValueError`: If message is empty or exceeds 5000 characters
- `ValueError`: If channel_id format is invalid (must contain "/channels/")
- `AuthError`: If GRAPH_ACCESS_TOKEN is expired or invalid
- `httpx.HTTPError`: If Microsoft Graph API request fails

**Example Usage:**
```python
from m365.teams import send_teams_message

# Send a simple message
result = await send_teams_message(
    channel_id="abc123def456/channels/general789",
    message="Team meeting starts in 15 minutes!"
)

print(f"Message sent with ID: {result['id']}")
```

**Microsoft Graph API Details:**
- Endpoint: `POST /teams/{team_id}/channels/{channel_id}/messages`
- Required Permission: `ChannelMessage.Send`
- Token Format: Bearer token in Authorization header

**Notes:**
- Channel ID must be obtained from Teams admin or Graph API
- Messages are posted immediately (no scheduling)
- Rich formatting (markdown, mentions) not currently supported
- Maximum message length enforced by Microsoft Graph is 5000 characters

## Common Patterns

### Sending notifications to multiple channels
```python
channels = [
    "team1/channels/general",
    "team2/channels/announcements"
]

for channel in channels:
    await send_teams_message(channel, "System maintenance at 2pm")
```

### Error handling
```python
try:
    result = await send_teams_message(channel_id, message)
except ValueError as e:
    print(f"Invalid input: {e}")
except Exception as e:
    print(f"Failed to send: {e}")
```
