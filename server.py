 # src/server.py
import os
import json
import logging
from typing import Any
from fastmcp import FastMCP
from dotenv import load_dotenv
import httpx
from auth import M365Auth
#import uvicorn

# Load environment variables
load_dotenv()
USER_ID = os.getenv("USER_ID" )

# Configure logging to stderr (CRITICAL: never stdout in stdio mode)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]  # Goes to stderr by default
)
logger = logging.getLogger(__name__)

# Initialize MCP server with FastMCP
mcp = FastMCP("custom-m365-integration")

# === MICROSOFT GRAPH API HELPER FUNCTIONS ===
#async def get_graph_token() -> str:
 #   """Get Microsoft Graph API access token"""
  #  # TODO: Implement proper OAuth authentication
    # For now, return a placeholder - you need to implement auth.py integration
   # token = os.getenv("GRAPH_ACCESS_TOKEN")
    #if not token:
     #   raise ValueError("GRAPH_ACCESS_TOKEN not set in environment")
    #return token

# Initialize auth (do this once at module level, after imports)
_auth = None

async def get_graph_token() -> str:
    """Get Microsoft Graph API access token via OAuth"""
    global _auth
    try:
        if _auth is None:
            _auth = M365Auth()
        
        # Synchronous call to get_access_token
        token = _auth.get_access_token(
            scopes=["https://graph.microsoft.com/.default"]
        )
        return token
    except Exception as e:
        logger.error(f"Failed to get token: {e}")
        raise ValueError(f"Authentication failed: {e}")    

async def fetch_recent_documents() -> list[dict]:
    """Fetch recent SharePoint documents via Microsoft Graph API"""
    try:
        token = await get_graph_token()
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://graph.microsoft.com/v1.0/users/{USER_ID}/drive/recent",
                headers={"Authorization": f"Bearer {token}"},
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()
            return data.get("value", [])
    except Exception as e:
        logger.error(f"Failed to fetch documents: {str(e)}")
        return []

async def fetch_unread_emails() -> list[dict]:
    """Fetch unread emails from Outlook via Microsoft Graph API"""
    try:
        token = await get_graph_token()
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://graph.microsoft.com/v1.0/users/{USER_ID}/messages?$filter=isRead eq false&$top=10",
                headers={"Authorization": f"Bearer {token}"},
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()
            return data.get("value", [])
    except Exception as e:
        logger.error(f"Failed to fetch emails: {str(e)}")
        return []

async def post_teams_message(channel_id: str, message: str, user_id: str) -> dict:
    """Post a message to Teams channel via Microsoft Graph API"""
    try:
        token = await get_graph_token()
        # Extract team_id and channel_id from the channel_id parameter
        # Format expected: "team_id/channels/channel_id"
        parts = channel_id.split("/channels/")
        if len(parts) != 2:
            raise ValueError("Invalid channel_id format. Expected: 'team_id/channels/channel_id'")

        team_id, chan_id = parts

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"https://graph.microsoft.com/v1.0/teams/{team_id}/channels/{chan_id}/messages",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                },
                json={
                    "body": {
                        "content": message
                    }
                },
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()
    except Exception as e:
        logger.error(f"Failed to post Teams message: {str(e)}")
        raise

async def upload_to_sharepoint(site_id: str, filename: str, content: str, user_id: str) -> dict:
    """Upload a document to SharePoint via Microsoft Graph API"""
    try:
        token = await get_graph_token()
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"https://graph.microsoft.com/v1.0/sites/{site_id}/drive/root:/{filename}:/content",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "text/plain"
                },
                content=content.encode('utf-8'),
                timeout=30.0
            )
            response.raise_for_status()
            result = response.json()
            return {
                "id": result.get("id"),
                "name": result.get("name"),
                "webUrl": result.get("webUrl"),
                "size": result.get("size")
            }
    except Exception as e:
        logger.error(f"Failed to upload to SharePoint: {str(e)}")
        raise

# === FILESYSTEM RESOURCES (for Code Execution Mode) ===
from pathlib import Path

# Get base directory for filesystem
try:
    MCP_FS_BASE = Path(__file__).parent / "mcp_fs"
except NameError:
    # Fallback when __file__ is not defined (e.g., during testing)
    MCP_FS_BASE = Path(os.getcwd()) / "mcp_fs"

@mcp.resource("file://{path}")
async def serve_file(path: str) -> str:
    """Serve documentation and example files for code execution mode"""
    try:
        # Clean and validate path
        clean_path = path.lstrip("/")
        file_path = MCP_FS_BASE / clean_path

        # Security: ensure path is within mcp_fs directory
        if not file_path.resolve().is_relative_to(MCP_FS_BASE.resolve()):
            raise ValueError(f"Access denied: {path}")

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        if file_path.is_dir():
            # List directory contents
            items = []
            for item in sorted(file_path.iterdir()):
                item_type = "dir" if item.is_dir() else "file"
                items.append(f"{item_type}: {item.name}")
            return "\n".join(items)

        # Return file contents
        return file_path.read_text(encoding='utf-8')

    except Exception as e:
        logger.error(f"Error serving file {path}: {e}")
        raise

@mcp.resource("file://")
async def list_root() -> str:
    """List available directories in the MCP filesystem"""
    return """M365 MCP Server - Code Execution Mode

Available directories:
  /tools/      - API documentation (teams.md, sharepoint.md, outlook.md)
  /examples/   - Code samples (send_message.py, upload_doc.py, fetch_emails.py)
  /skills/     - Saved helper scripts (created by Claude)
  /README.md   - Server overview and quick start guide

Start by reading: file://README.md
"""

# === RESOURCES (Read-only data access) ===
@mcp.resource("m365://documents/recent")
async def get_recent_documents() -> str:
    """Get list of recently modified SharePoint documents"""
    logger.info("Fetching recent documents")
    documents = await fetch_recent_documents()
    return json.dumps(documents, indent=2)

@mcp.resource("m365://emails/unread")
async def get_unread_emails() -> str:
    """Get unread emails from Outlook inbox"""
    logger.info("Fetching unread emails")
    emails = await fetch_unread_emails()
    return json.dumps(emails, indent=2)

# === TOOLS (Executable functions) ===
@mcp.tool()
async def send_teams_message(
    channel_id: str,
    message: str,
    user_id: str = "default-user"
) -> str:
    """
    Send a message to a Microsoft Teams channel.

    Args:
        channel_id: Teams channel identifier in format 'team_id/channels/channel_id'
        message: Message content to send (1-5000 characters)
        user_id: User ID for audit logging (default: 'default-user')

    Returns:
        Confirmation message with message ID
    """
    logger.info(f"User {user_id} sending Teams message to {channel_id}")

    # Input validation
    if not message or len(message) > 5000:
        raise ValueError("Message must be 1-5000 characters")

    # Implement with Microsoft Graph API
    try:
        result = await post_teams_message(channel_id, message, user_id)
        logger.info(f"Message sent successfully: {result.get('id', 'unknown')}")
        return f"Message sent successfully. ID: {result.get('id', 'N/A')}"

    except Exception as e:
        logger.error(f"Failed to send message: {str(e)}")
        raise

@mcp.tool()
async def create_sharepoint_document(
    site_id: str,
    filename: str,
    content: str,
    user_id: str = "default-user"
) -> str:
    """
    Create a document in SharePoint.

    Args:
        site_id: SharePoint site identifier
        filename: Name for the document (must end with .txt, .md, or .docx)
        content: Document content
        user_id: User ID for audit logging (default: 'default-user')

    Returns:
        JSON string with document URL and metadata
    """
    logger.info(f"User {user_id} creating document: {filename}")

    # Validate inputs
    if not filename.endswith(('.txt', '.md', '.docx')):
        raise ValueError("Unsupported file format. Must be .txt, .md, or .docx")

    # Implement SharePoint upload logic
    result = await upload_to_sharepoint(site_id, filename, content, user_id)
    return json.dumps(result, indent=2)

@mcp.tool()
async def send_chat_message(
    user_email: str,
    message: str
) -> str:
    """
    Send a 1:1 chat message to a user.
    
    Args:
        user_email: The recipient's email address
        message: Message content to send
    
    Returns:
        Confirmation with message ID
    """
    try:
        token = await get_graph_token()
        async with httpx.AsyncClient() as client:
            # Get current user's ID first
            me_response = await client.get(
                f"https://graph.microsoft.com/v1.0/users/{USER_ID}",
                headers={"Authorization": f"Bearer {token}"},
                timeout=30.0
            )
            me_response.raise_for_status()
            my_id = me_response.json().get("id")
            
            # Create or get existing 1:1 chat with BOTH members
            chat_response = await client.post(
                "https://graph.microsoft.com/v1.0/chats",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                },
                json={
                    "chatType": "oneOnOne",
                    "members": [
                        {
                            "@odata.type": "#microsoft.graph.aadUserConversationMember",
                            "roles": ["owner"],
                            "user@odata.bind": f"https://graph.microsoft.com/v1.0/users('{my_id}')"
                        },
                        {
                            "@odata.type": "#microsoft.graph.aadUserConversationMember",
                            "roles": ["owner"],
                            "user@odata.bind": f"https://graph.microsoft.com/v1.0/users('{user_email}')"
                        }
                    ]
                },
                timeout=30.0
            )
            chat_response.raise_for_status()
            chat_data = chat_response.json()
            chat_id = chat_data.get("id")
            
            if not chat_id:
                raise ValueError(f"Failed to create chat: {chat_data}")
            
            # Send message to chat
            msg_response = await client.post(
                f"https://graph.microsoft.com/v1.0/chats/{chat_id}/messages",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                },
                json={"body": {"content": message}},
                timeout=30.0
            )
            msg_response.raise_for_status()
            return f"Message sent to {user_email}"
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error: {e.response.status_code} - {e.response.text}")
        raise ValueError(f"Failed to send chat: {e.response.text}")
    except Exception as e:
        logger.error(f"Failed to send chat: {e}")
        raise

# 2. Get My Calendar Events
@mcp.tool()
async def get_my_calendar(
    days: int = 7
) -> str:
    """
    Get upcoming calendar events.
    
    Args:
        days: Number of days to look ahead (default: 7)
    
    Returns:
        JSON list of upcoming events
    """
    from datetime import datetime, timedelta
    
    try:
        token = await get_graph_token()
        start = datetime.utcnow().isoformat() + "Z"
        end = (datetime.utcnow() + timedelta(days=days)).isoformat() + "Z"
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://graph.microsoft.com/v1.0/users/{USER_ID}/calendarView?startDateTime={start}&endDateTime={end}",
                headers={"Authorization": f"Bearer {token}"},
                timeout=30.0
            )
            response.raise_for_status()
            events = response.json().get("value", [])
            
            # Simplify output
            simplified = [
                {
                    "subject": e.get("subject"),
                    "start": e.get("start", {}).get("dateTime"),
                    "end": e.get("end", {}).get("dateTime"),
                    "location": e.get("location", {}).get("displayName")
                }
                for e in events
            ]
            return json.dumps(simplified, indent=2)
    except Exception as e:
        logger.error(f"Failed to get calendar: {e}")
        raise
# Search My OneDrive Files
@mcp.tool()
async def search_my_files(
    query: str,
    limit: int = 10
) -> str:
    """
    Search files in your OneDrive.
    
    Args:
        query: Search term
        limit: Max results (default: 10)
    
    Returns:
        JSON list of matching files
    """
    try:
        token = await get_graph_token()
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://graph.microsoft.com/v1.0/users/{USER_ID}/drive/root/search(q='{query}')?$top={limit}",
                headers={"Authorization": f"Bearer {token}"},
                timeout=30.0
            )
            response.raise_for_status()
            files = response.json().get("value", [])
            
            simplified = [
                {
                    "name": f.get("name"),
                    "webUrl": f.get("webUrl"),
                    "size": f.get("size"),
                    "lastModified": f.get("lastModifiedDateTime")
                }
                for f in files
            ]
            return json.dumps(simplified, indent=2)
    except Exception as e:
        logger.error(f"Failed to search files: {e}")
        raise 

#create a todo task
@mcp.tool()
async def create_todo_task(
    title: str,
    due_date: str = None,
    list_name: str = "Tasks"
) -> str:
    """
    Create a task in Microsoft To-Do.
    
    Args:
        title: Task title
        due_date: Optional due date (YYYY-MM-DD)
        list_name: Task list name (default: "Tasks")
    
    Returns:
        Confirmation with task ID
    """
    try:
        token = await get_graph_token()
        async with httpx.AsyncClient() as client:
            # Get task lists
            lists_response = await client.get(
                f"https://graph.microsoft.com/v1.0/users/{USER_ID}/todo/lists",
                headers={"Authorization": f"Bearer {token}"},
                timeout=30.0
            )
            lists_data = lists_response.json().get("value", [])
            
            # Find matching list
            task_list = next((l for l in lists_data if l["displayName"] == list_name), None)
            if not task_list:
                return f"Task list '{list_name}' not found"
            
            # Create task
            task_body = {"title": title}
            if due_date:
                task_body["dueDateTime"] = {
                    "dateTime": f"{due_date}T00:00:00",
                    "timeZone": "UTC"
                }
            
            response = await client.post(
                f"https://graph.microsoft.com/v1.0/users/{USER_ID}/todo/lists/{task_list['id']}/tasks",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                },
                json=task_body,
                timeout=30.0
            )
            response.raise_for_status()
            task = response.json()
            return f"Task created: {task.get('title')} (ID: {task.get('id')})"
    except Exception as e:
        logger.error(f"Failed to create task: {e}")
        raise

#send an email via outlook
@mcp.tool()
async def send_email(
    to: str,
    subject: str,
    body: str,
    is_html: bool = False
) -> str:
    """
    Send an email via Outlook.
    
    Args:
        to: Recipient email address
        subject: Email subject
        body: Email body content
        is_html: Whether body is HTML (default: False)
    
    Returns:
        Confirmation message
    """
    try:
        token = await get_graph_token()
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"https://graph.microsoft.com/v1.0/users/{USER_ID}/sendMail",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                },
                json={
                    "message": {
                        "subject": subject,
                        "body": {
                            "contentType": "HTML" if is_html else "Text",
                            "content": body
                        },
                        "toRecipients": [
                            {"emailAddress": {"address": to}}
                        ]
                    }
                },
                timeout=30.0
            )
            response.raise_for_status()
            return f"Email sent to {to}"
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        raise

# === PROMPTS (Pre-written templates) ===
@mcp.prompt()
async def weekly_report(team_name: str) -> str:
    """
    Generate weekly team status report from M365 data.

    Args:
        team_name: Name of the team

    Returns:
        Prompt template for generating a weekly report
    """
    return f"""Generate a weekly status report for {team_name} including:
- Key accomplishments from Teams channels
- Recent SharePoint document updates
- Action items from Outlook emails

Please summarize in a professional format suitable for management review."""

# Run server
if __name__ == "__main__":
    mcp.run(transport="stdio") 
   #mcp.run(transport="streamable-http", host="127.0.0.1", port=8000)


#if __name__ == "__main__":
 #   app = mcp.get_asgi_app()  # Note: get_app() not get_asgi_app()
  #  uvicorn.run(app, host="127.0.0.1", port=8080)