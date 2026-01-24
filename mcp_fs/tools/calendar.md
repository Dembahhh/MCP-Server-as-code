# Calendar Operations

API for accessing calendar events from Microsoft Outlook/Exchange.

## Available Functions

### get_my_calendar(days) -> str

Retrieve upcoming calendar events from your Outlook calendar.

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `days` | integer | No | 7 | Number of days to look ahead |

**Returns:**
```python
[
    {
        "subject": "Team Standup",
        "start": "2025-11-27T09:00:00.0000000",
        "end": "2025-11-27T09:30:00.0000000",
        "location": "Conference Room A"
    },
    {
        "subject": "1:1 with Manager",
        "start": "2025-11-27T14:00:00.0000000",
        "end": "2025-11-27T14:30:00.0000000",
        "location": "Teams Meeting"
    }
    # ... more events
]
```

**Example Usage:**
```python
import json

# Get events for the next 7 days (default)
events_json = await get_my_calendar()
events = json.loads(events_json)

print(f"You have {len(events)} upcoming events\n")

# Display each event
for event in events:
    print(f"Subject: {event['subject']}")
    print(f"Start: {event['start']}")
    print(f"Location: {event['location']}")
    print()
```

**Microsoft Graph API Details:**
- Endpoint: `GET /me/calendarView?startDateTime={start}&endDateTime={end}`
- Required Permission: `Calendars.Read` (delegated, no admin consent needed)
- Time Zone: Returns times in UTC

**Notes:**
- Only returns events from your primary calendar
- All-day events are included
- Recurring events appear as individual instances
- Times are in ISO 8601 format (UTC)

---

## Common Patterns

### Get today's meetings
```python
import json

events_json = await get_my_calendar(days=1)
events = json.loads(events_json)

print(f"Today's meetings ({len(events)} total):")
for event in events:
    time = event['start'].split('T')[1][:5]  # Extract HH:MM
    print(f"  {time} - {event['subject']}")
```

### Find meetings at a specific location
```python
import json

events_json = await get_my_calendar(days=7)
events = json.loads(events_json)

# Find all Teams meetings
teams_meetings = [
    e for e in events
    if 'teams' in (e['location'] or '').lower()
]

print(f"You have {len(teams_meetings)} Teams meetings this week")
```

### Check for scheduling conflicts
```python
import json
from datetime import datetime

events_json = await get_my_calendar(days=1)
events = json.loads(events_json)

# Sort by start time
events.sort(key=lambda x: x['start'])

# Check for overlaps
for i in range(len(events) - 1):
    current_end = events[i]['end']
    next_start = events[i + 1]['start']

    if current_end > next_start:
        print(f"Conflict: {events[i]['subject']} overlaps with {events[i+1]['subject']}")
```

### Get meeting-free time slots
```python
import json

events_json = await get_my_calendar(days=1)
events = json.loads(events_json)

print("Busy times today:")
for event in events:
    start = event['start'].split('T')[1][:5]
    end = event['end'].split('T')[1][:5]
    print(f"  {start} - {end}: {event['subject']}")
```

---

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| `GRAPH_ACCESS_TOKEN not set` | Missing token | Set token in `.env` file |
| `401 Unauthorized` | Token expired | Get fresh token from Graph Explorer |
| `403 Forbidden` | Missing `Calendars.Read` permission | Request permission in Azure AD |

---

## Field Reference

### Event Object Fields

| Field | Type | Description |
|-------|------|-------------|
| `subject` | string | Event title/subject |
| `start` | string | Start time (ISO 8601 UTC) |
| `end` | string | End time (ISO 8601 UTC) |
| `location` | string | Meeting location or null |

---

## Tips for Token Efficiency

1. **Request only what you need**: Use smaller `days` value
   ```python
   # Good - only get today
   events = await get_my_calendar(days=1)

   # Avoid - gets too much data
   events = await get_my_calendar(days=30)
   ```

2. **Process locally**: Filter and summarize before returning
   ```python
   # Good - return summary
   summary = f"You have {len(events)} meetings today"
   ```

3. **Cache results**: Don't call repeatedly for same data
   ```python
   # Fetch once, use multiple times
   events_json = await get_my_calendar()
   events = json.loads(events_json)
   # ... process events multiple ways
   ```
