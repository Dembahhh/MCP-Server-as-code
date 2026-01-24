# SharePoint Operations

API for managing documents and files in SharePoint sites.

## Available Functions

### create_sharepoint_document(site_id: str, filename: str, content: str) -> dict

Upload or create a document in a SharePoint site.

**Parameters:**
- `site_id` (str, required): SharePoint site identifier
  - Example: `"contoso.sharepoint.com,abc123,def456"`
  - Format: `"{hostname},{site_id},{web_id}"`
- `filename` (str, required): Name for the document
  - Supported formats: `.txt`, `.md`, `.docx`
  - Must include file extension
  - Example: `"quarterly_report.txt"`
- `content` (str, required): Document content (text-based files only)
  - Encoding: UTF-8
  - No size limit enforced by MCP (Graph API limits apply)

**Returns:**
```python
{
    "id": "file_id_string",
    "name": "filename.txt",
    "webUrl": "https://sharepoint.com/sites/team/Documents/filename.txt",
    "size": 1024  # Size in bytes
}
```

**Raises:**
- `ValueError`: If filename doesn't end with `.txt`, `.md`, or `.docx`
- `AuthError`: If GRAPH_ACCESS_TOKEN is expired or invalid
- `httpx.HTTPError`: If upload fails (network, permissions, etc.)

**Example Usage:**
```python
from m365.sharepoint import create_sharepoint_document

# Upload a text document
result = await create_sharepoint_document(
    site_id="contoso.sharepoint.com,abc123,def456",
    filename="meeting_notes.txt",
    content="Team sync meeting - Nov 24, 2025\n\n- Discussed Q4 goals\n- Action items..."
)

print(f"Document uploaded: {result['webUrl']}")
print(f"File size: {result['size']} bytes")
```

**Microsoft Graph API Details:**
- Endpoint: `PUT /sites/{site_id}/drive/root:/{filename}:/content`
- Required Permission: `Files.ReadWrite`, `Sites.ReadWrite.All`
- Content-Type: `text/plain` (for .txt and .md files)

---

### get_recent_documents() -> list[dict]

Fetch recently modified documents from the user's OneDrive/SharePoint.

**Parameters:** None

**Returns:**
```python
[
    {
        "id": "document_id",
        "name": "report.docx",
        "lastModifiedDateTime": "2025-11-24T10:30:00Z",
        "webUrl": "https://sharepoint.com/...",
        "size": 2048,
        "createdBy": {"user": {"displayName": "John Doe"}}
    },
    # ... more documents
]
```

**Example Usage:**
```python
from m365.sharepoint import get_recent_documents

# Get recent documents
docs = await get_recent_documents()

# Process only documents modified today
import datetime
today = datetime.date.today().isoformat()

recent_today = [
    doc for doc in docs
    if doc['lastModifiedDateTime'].startswith(today)
]

print(f"Documents modified today: {len(recent_today)}")
for doc in recent_today:
    print(f"- {doc['name']}: {doc['webUrl']}")
```

**Microsoft Graph API Details:**
- Endpoint: `GET /me/drive/recent`
- Required Permission: `Files.Read`, `Files.Read.All`
- Returns: Up to 200 recent items by default

**Notes:**
- Results are sorted by last modified date (newest first)
- Includes both OneDrive and SharePoint documents
- May include files from shared libraries

## Common Patterns

### Upload multiple files
```python
files = {
    "notes.txt": "Meeting notes content...",
    "summary.md": "# Project Summary\n...",
}

for filename, content in files.items():
    result = await create_sharepoint_document(
        site_id="your_site_id",
        filename=filename,
        content=content
    )
    print(f"Uploaded: {result['name']}")
```

### Check if document was modified recently
```python
docs = await get_recent_documents()

# Find specific document
target = next(
    (d for d in docs if d['name'] == 'budget.xlsx'),
    None
)

if target:
    print(f"Last modified: {target['lastModifiedDateTime']}")
else:
    print("Document not found in recent files")
```

### Error handling for uploads
```python
try:
    result = await create_sharepoint_document(
        site_id=site_id,
        filename="report.pdf",  # Invalid extension
        content=content
    )
except ValueError as e:
    print(f"Unsupported file type: {e}")
    # Convert to .txt or .md instead
    result = await create_sharepoint_document(
        site_id=site_id,
        filename="report.txt",
        content=content
    )
```

## Getting Your Site ID

To find your SharePoint site ID:

```python
# Use Graph API to list sites
# GET https://graph.microsoft.com/v1.0/sites?search=*
# Look for "id" field in the response
```

Or use SharePoint admin UI:
1. Navigate to your SharePoint site
2. Site Settings ’ Site Information
3. Copy the Site ID from the URL or settings page
