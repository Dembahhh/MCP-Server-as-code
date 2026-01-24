# M365 MCP Server - Code Execution Mode

Microsoft 365 integration server for Claude using the Model Context Protocol (MCP) with code execution support.

## Overview

This MCP server provides filesystem-based access to Microsoft 365 services, allowing Claude to write Python code that interacts with:

- **Microsoft Teams**: Send messages to channels
- **SharePoint**: Upload/download documents, access recent files  
- **Outlook**: Fetch and analyze emails

**Token Efficiency**: By using code execution mode, this server achieves **90-98% token reduction** compared to traditional tool-based MCP servers.

## Quick Start

### 1. Explore Available APIs

```
/tools/
  teams.md       - Teams messaging operations
  sharepoint.md  - SharePoint document management
  outlook.md     - Outlook email access
```

### 2. View Example Code

```
/examples/
  send_message.py   - Send Teams messages
  upload_doc.py     - Upload SharePoint docs
  fetch_emails.py   - Analyze unread emails
```

### 3. Write Code in Claude

Claude can now write Python code like:

```python
from m365.outlook import get_unread_emails

# Fetch emails
emails = await get_unread_emails()

# Process locally (saves tokens!)
urgent = [e for e in emails if e['importance'] == 'high']

# Return minimal summary
print(f"You have {len(urgent)} urgent emails")
```

## How It Works

### Traditional MCP (High Token Usage)
```
Claude: "Check my emails"
  → MCP tool call: get_unread_emails()
  → Returns 10 full email objects (5000+ tokens)
  → Claude reads all 5000 tokens
  → Claude: "You have 3 urgent emails"
```

### Code Execution Mode (Low Token Usage)
```
Claude: "Check my emails"
  → Writes Python code to fetch and filter emails
  → Code runs in sandbox, processes locally
  → Returns: "3 urgent emails" (50 tokens)
  → 99% token savings!
```

## Directory Structure

```
mcp_fs/
├── README.md           ← You are here
├── tools/              ← API documentation
│   ├── teams.md
│   ├── sharepoint.md
│   └── outlook.md
├── examples/           ← Code examples
│   ├── send_message.py
│   ├── upload_doc.py
│   └── fetch_emails.py
└── skills/             ← Saved helper scripts (created by Claude)
```

## Available APIs

### Teams (`tools/teams.md`)
- `send_teams_message(channel_id, message)` - Send message to Teams channel

### SharePoint (`tools/sharepoint.md`)
- `create_sharepoint_document(site_id, filename, content)` - Upload document
- `get_recent_documents()` - Fetch recent files

### Outlook (`tools/outlook.md`)
- `get_unread_emails()` - Fetch unread emails (up to 10)

## Configuration

This server requires:

1. **Microsoft Graph API Access Token**
   - Set via `GRAPH_ACCESS_TOKEN` environment variable
   - Obtain from Microsoft Graph Explorer or Azure AD app

2. **Permissions Required**
   - `ChannelMessage.Send` (Teams)
   - `Files.ReadWrite`, `Sites.ReadWrite.All` (SharePoint)
   - `Mail.Read`, `Mail.ReadWrite` (Outlook)

3. **Claude Desktop Config**
   ```json
   {
     "mcpServers": {
       "m365-student": {
         "command": "path/to/python",
         "args": ["path/to/server.py"],
         "env": {
           "GRAPH_ACCESS_TOKEN": "your_token_here"
         }
       }
     }
   }
   ```

## Best Practices for Token Efficiency

### ✅ DO: Process data locally

```python
emails = await get_unread_emails()

# Good - filter and summarize locally
urgent_count = len([e for e in emails if e['importance'] == 'high'])
print(f"Urgent: {urgent_count}")
```

### ❌ DON'T: Return full datasets

```python
emails = await get_unread_emails()

# Bad - returns full data to Claude (wastes tokens)
return emails  # 5000+ tokens
```

### ✅ DO: Use helper scripts

```python
# Save reusable logic to /skills/
# Claude can reuse across conversations
```

### ❌ DON'T: Fetch more data than needed

```python
# Bad - fetches everything
all_docs = await get_all_documents()  # Thousands of files

# Good - limit scope
recent_docs = await get_recent_documents()  # Only 10-20 files
```

## Security Notes

- **Token Expiry**: Graph API tokens expire in ~1 hour. Implement refresh logic.
- **Sandboxing**: Code execution runs in a sandboxed environment
- **Sensitive Data**: Never log or expose tokens/credentials in code
- **Permissions**: Only request minimum required Graph API permissions

## Troubleshooting

**"AuthError: Token expired"**
- Refresh your `GRAPH_ACCESS_TOKEN` in the config
- Get new token from https://developer.microsoft.com/graph/graph-explorer

**"Invalid channel_id format"**
- Teams channel IDs must be: `"team_id/channels/channel_id"`
- Get IDs from Teams admin or Graph API

**"Unsupported file format"**
- SharePoint upload only supports: `.txt`, `.md`, `.docx`
- Convert other formats to text first

## Learn More

- **Microsoft Graph API Docs**: https://learn.microsoft.com/graph
- **MCP Specification**: https://modelcontextprotocol.io
- **Anthropic Blog**: Code Execution with MCP

---

**Ready to use!** Open any `.md` file in `/tools/` to see full API documentation and examples.
