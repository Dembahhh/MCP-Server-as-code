# Microsoft To-Do Operations

API for creating tasks in Microsoft To-Do.

## Available Functions

### create_todo_task(title, due_date, list_name) -> str

Create a new task in Microsoft To-Do.

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `title` | string | Yes | - | Task title/description |
| `due_date` | string | No | None | Due date in YYYY-MM-DD format |
| `list_name` | string | No | "Tasks" | Name of the task list |

**Returns:**
```python
"Task created: Review budget proposal (ID: AAMkADI5...)"
```

**Example Usage:**
```python
# Create a simple task
result = await create_todo_task(
    title="Review Q4 budget proposal"
)
print(result)
# Output: Task created: Review Q4 budget proposal (ID: AAMkADI5...)

# Create a task with due date
result = await create_todo_task(
    title="Submit expense report",
    due_date="2025-12-01"
)
print(result)

# Create a task in a specific list
result = await create_todo_task(
    title="Call client about renewal",
    due_date="2025-11-30",
    list_name="Work"
)
print(result)
```

**Microsoft Graph API Details:**
- Endpoint (Get Lists): `GET /me/todo/lists`
- Endpoint (Create Task): `POST /me/todo/lists/{list-id}/tasks`
- Required Permission: `Tasks.ReadWrite` (delegated, no admin consent needed)

**Notes:**
- The task list must already exist in To-Do
- If list_name doesn't match any existing list, returns an error
- Tasks are created as "not completed"
- Due dates are set to midnight UTC on the specified date

---

## Common Patterns

### Create a quick reminder task
```python
result = await create_todo_task(
    title="Follow up with John about meeting"
)
print(result)
```

### Create task with deadline
```python
result = await create_todo_task(
    title="Complete project documentation",
    due_date="2025-12-15"
)
print(result)
```

### Create tasks from a list
```python
tasks_to_create = [
    {"title": "Review PR #123", "due_date": "2025-11-28"},
    {"title": "Update documentation", "due_date": "2025-11-29"},
    {"title": "Deploy to staging", "due_date": "2025-11-30"},
]

for task in tasks_to_create:
    result = await create_todo_task(
        title=task["title"],
        due_date=task["due_date"],
        list_name="Development"
    )
    print(result)
```

### Create task in personal list
```python
# Create in personal tasks (non-work)
result = await create_todo_task(
    title="Buy groceries",
    list_name="Personal"
)
print(result)
```

### Create actionable task from email
```python
# After reading emails, create follow-up tasks
result = await create_todo_task(
    title="Reply to Jane's email about Q4 projections",
    due_date="2025-11-27",
    list_name="Work"
)
print(result)
```

---

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| `GRAPH_ACCESS_TOKEN not set` | Missing token | Set token in `.env` file |
| `401 Unauthorized` | Token expired | Get fresh token from Graph Explorer |
| `403 Forbidden` | Missing `Tasks.ReadWrite` permission | Request permission in Azure AD |
| `Task list 'X' not found` | List doesn't exist | Create the list in To-Do first, or use "Tasks" |
| `400 Bad Request` | Invalid due_date format | Use YYYY-MM-DD format |

---

## Field Reference

### Response Object

| Field | Type | Description |
|-------|------|-------------|
| Result | string | Confirmation with task title and ID |

### Task Properties Created

| Property | Value | Description |
|----------|-------|-------------|
| `title` | User provided | Task description |
| `status` | `notStarted` | Initial task status |
| `importance` | `normal` | Default importance level |
| `dueDateTime` | User provided or null | Due date in UTC |

---

## Available Task Lists

The default "Tasks" list always exists. Other common lists include:
- `Tasks` (default, always exists)
- `Work`
- `Personal`
- `Shopping`
- Custom lists you've created

To see your lists, check the Microsoft To-Do app or web interface.

---

## Tips for Best Practices

1. **Be specific with task titles**: Clear titles are easier to act on
   ```python
   # Good - specific and actionable
   title = "Call John at 555-1234 to discuss Q4 budget"

   # Less effective - vague
   title = "Call John"
   ```

2. **Set realistic due dates**: Don't overload yourself
   ```python
   # Good - spaced out
   await create_todo_task(title="Task 1", due_date="2025-11-27")
   await create_todo_task(title="Task 2", due_date="2025-11-28")
   ```

3. **Use appropriate lists**: Organize by context
   ```python
   # Work tasks
   await create_todo_task(title="Review PR", list_name="Work")

   # Personal tasks
   await create_todo_task(title="Gym", list_name="Personal")
   ```

4. **Create tasks from meetings/emails**: Capture action items
   ```python
   # After a meeting, create follow-up tasks
   await create_todo_task(
       title="Send meeting notes to team",
       due_date="2025-11-27",
       list_name="Work"
   )
   ```
