"""
Example: Fetch and analyze unread emails

This example shows Claude how to fetch and analyze emails efficiently.
In code execution mode, Claude can call MCP tools directly without imports.
This demonstrates the token-efficient pattern: fetch data, process locally, return summary.

NOTE: This is a documentation template, not executable Python code.
The 'await' syntax works in Claude's code execution environment.
"""

from datetime import datetime, timezone
from collections import Counter

# Fetch unread emails using the MCP resource
# In Claude's execution environment, MCP tools are available directly
try:
    emails = await fetch_unread_emails()  # type: ignore

    if not emails:
        print("✓ No unread emails. Inbox is clear!")
    else:
        # Process emails locally (saves tokens!)
        print(f"\n📧 Inbox Summary\n{'='*50}")
        print(f"Total unread: {len(emails)}")

        # Count by importance
        urgent = [e for e in emails if e['importance'] == 'high']
        print(f"Urgent emails: {len(urgent)}")

        # Count emails with attachments
        with_attachments = [e for e in emails if e['hasAttachments']]
        print(f"With attachments: {len(with_attachments)}")

        # Group by sender
        senders = [e['from']['emailAddress']['address'] for e in emails]
        sender_counts = Counter(senders).most_common(3)

        print(f"\nTop senders:")
        for sender, count in sender_counts:
            print(f"  • {sender}: {count} email(s)")

        # Show urgent emails
        if urgent:
            print(f"\n🚨 Urgent Emails:")
            for email in urgent:
                sender = email['from']['emailAddress']['name']
                subject = email['subject']
                preview = email['bodyPreview'][:60] + "..."
                print(f"\n  From: {sender}")
                print(f"  Subject: {subject}")
                print(f"  Preview: {preview}")

        # Emails received today
        today = datetime.now(timezone.utc).date()
        today_emails = [
            e for e in emails
            if datetime.fromisoformat(
                e['receivedDateTime'].replace('Z', '+00:00')
            ).date() == today
        ]

        print(f"\n📅 Received today: {len(today_emails)}")

except Exception as e:
    print(f"✗ Failed to fetch emails: {e}")
