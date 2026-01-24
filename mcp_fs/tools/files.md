# OneDrive File Operations

API for searching files in your personal OneDrive storage.

## Available Functions

### search_my_files(query, limit) -> str

Search for files in your OneDrive by name or content.

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `query` | string | Yes | - | Search term (searches names and content) |
| `limit` | integer | No | 10 | Maximum number of results to return |

**Returns:**
```python
[
    {
        "name": "Q4 Project Report.docx",
        "webUrl": "https://company-my.sharepoint.com/personal/user/Documents/Q4 Project Report.docx",
        "size": 45678,
        "lastModified": "2025-11-25T14:30:00Z"
    },
    {
        "name": "Project Budget.xlsx",
        "webUrl": "https://company-my.sharepoint.com/personal/user/Documents/Project Budget.xlsx",
        "size": 23456,
        "lastModified": "2025-11-24T09:15:00Z"
    }
    # ... more files (up to limit)
]
```

**Example Usage:**
```python
import json

# Search for project-related files
files_json = await search_my_files(query="project", limit=5)
files = json.loads(files_json)

print(f"Found {len(files)} files matching 'project':\n")

for file in files:
    size_kb = file['size'] / 1024
    print(f"Name: {file['name']}")
    print(f"Size: {size_kb:.1f} KB")
    print(f"URL: {file['webUrl']}")
    print()
```

**Microsoft Graph API Details:**
- Endpoint: `GET /me/drive/root/search(q='{query}')?$top={limit}`
- Required Permission: `Files.Read` (delegated, no admin consent needed)
- Search Scope: Personal OneDrive only (not SharePoint sites)

**Notes:**
- Searches both file names and file content
- Results are ranked by relevance
- Only searches your personal OneDrive, not shared drives
- For SharePoint site files, use the SharePoint tools instead
- Maximum limit is 200 files per request

---

## Common Patterns

### Find all Excel files
```python
import json

files_json = await search_my_files(query=".xlsx", limit=20)
files = json.loads(files_json)

excel_files = [f for f in files if f['name'].endswith('.xlsx')]
print(f"Found {len(excel_files)} Excel files")

for file in excel_files:
    print(f"  - {file['name']}")
```

### Find recently modified files
```python
import json
from datetime import datetime, timedelta

files_json = await search_my_files(query="report", limit=20)
files = json.loads(files_json)

# Filter files modified in last 7 days
week_ago = datetime.utcnow() - timedelta(days=7)

recent = [
    f for f in files
    if datetime.fromisoformat(f['lastModified'].replace('Z', '+00:00')) > week_ago
]

print(f"Reports modified this week: {len(recent)}")
for file in recent:
    print(f"  - {file['name']} ({file['lastModified'][:10]})")
```

### Find large files
```python
import json

files_json = await search_my_files(query="*", limit=50)
files = json.loads(files_json)

# Files larger than 1MB
large_files = [f for f in files if f['size'] > 1_000_000]

# Sort by size descending
large_files.sort(key=lambda x: x['size'], reverse=True)

print("Large files (>1MB):")
for file in large_files[:10]:
    size_mb = file['size'] / 1_000_000
    print(f"  {file['name']}: {size_mb:.1f} MB")
```

### Search for specific document types
```python
import json

# Search for presentations
files_json = await search_my_files(query="presentation .pptx", limit=10)
files = json.loads(files_json)

print(f"Found {len(files)} presentations")
```

### Get file URLs for sharing
```python
import json

files_json = await search_my_files(query="quarterly report", limit=5)
files = json.loads(files_json)

print("Shareable links:")
for file in files:
    print(f"  {file['name']}: {file['webUrl']}")
```

---

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| `GRAPH_ACCESS_TOKEN not set` | Missing token | Set token in `.env` file |
| `401 Unauthorized` | Token expired | Get fresh token from Graph Explorer |
| `403 Forbidden` | Missing `Files.Read` permission | Request permission in Azure AD |
| Empty results | No matching files | Try broader search terms |

---

## Field Reference

### File Object Fields

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | File name with extension |
| `webUrl` | string | Direct link to file in OneDrive |
| `size` | integer | File size in bytes |
| `lastModified` | string | Last modified timestamp (ISO 8601 UTC) |

---

## Tips for Effective Searching

1. **Use specific terms**: More specific = better results
   ```python
   # Good - specific
   query = "Q4 2025 budget"

   # Less effective - too broad
   query = "budget"
   ```

2. **Search by file extension**: Find specific file types
   ```python
   query = ".pdf"      # Find PDFs
   query = ".docx"     # Find Word documents
   query = ".xlsx"     # Find Excel files
   ```

3. **Combine terms**: Search for multiple keywords
   ```python
   query = "project report 2025"
   ```

4. **Limit results**: Only get what you need
   ```python
   # Good - small limit for quick search
   files = await search_my_files(query="invoice", limit=5)

   # Avoid - large limit when you only need a few
   files = await search_my_files(query="*", limit=200)
   ```
