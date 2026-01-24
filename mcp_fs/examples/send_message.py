"""
Example: Send a message to Microsoft Teams

This example shows Claude how to send messages to Teams channels.
In code execution mode, Claude can call MCP tools directly without imports.

NOTE: This is a documentation template, not executable Python code.
The 'await' syntax works in Claude's code execution environment.
"""

# Configuration
channel_id = "your_team_id/channels/your_channel_id"
message = "Hello from Claude! This is an automated message."

# Send the message using the MCP tool
# In Claude's execution environment, MCP tools are available directly
try:
    result = await send_teams_message(  # type: ignore
        channel_id=channel_id,
        message=message
    )

    print(f"✓ Message sent successfully")
    print(f"  Message ID: {result['id']}")
    print(f"  Status: {result.get('status', 'sent')}")

except ValueError as e:
    print(f"✗ Invalid input: {e}")
except Exception as e:
    print(f"✗ Failed to send message: {e}")
