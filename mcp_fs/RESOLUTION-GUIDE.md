# 🔧 Resolution Guide - Fixing Your Errors

## ❌ Error 1: `can't open file 'srcserver.py'`

**Cause:** Windows command line merged `src\server.py` into `srcserver.py`

**Solution:** Use one of these commands:

```bash
# Option 1: Forward slash (works in CMD)
python src/server.py

# Option 2: Use venv Python directly (BEST)
venv\Scripts\python.exe src\server.py

# Option 3: Activate venv first
venv\Scripts\activate
python src/server.py
```

---

## ❌ Error 2: `EOF while parsing a value at line 2`

**Cause:** MCP server expects JSON-RPC input on stdin. When you run it directly, it's waiting for input and gets confused.

**This is NORMAL!** MCP servers communicate via stdin/stdout protocol. They're not meant to be run interactively.

**Solution:** Use the test script instead:

```bash
venv\Scripts\python.exe test_simple.py
```

---

## ❌ Error 3: `Token expired or invalid (401)`

**Cause:** Graph Explorer tokens expire after **1 hour**. The token you added earlier has expired.

**Solution:** Get a fresh token NOW:

### **Step-by-Step Token Refresh:**

1. **Visit Graph Explorer:**
   ```
   https://developer.microsoft.com/en-us/graph/graph-explorer
   ```

2. **Sign in** with your M365 account (if not already)

3. **Click your profile picture** (top right)

4. **Select "Access token"**

5. **Click "Copy"** button

6. **Edit .env file:**
   ```bash
   notepad .env
   ```

7. **Replace the ENTIRE token** on line 7:
   ```env
   GRAPH_ACCESS_TOKEN=paste-your-NEW-token-here
   ```

8. **Save and close**

9. **Test again:**
   ```bash
   venv\Scripts\python.exe test_simple.py
   ```

---

## ✅ Expected Output When Working:

```
============================================================
MCP SERVER SIMPLE TEST
============================================================

[TEST 1] Checking environment...
OK: Token found (length: 1504 chars)

[TEST 2] Checking dependencies...
OK: All required packages installed

[TEST 3] Testing Microsoft Graph API...
OK: Connected as Your Name
    Email: your@email.com

[TEST 4] Testing server functions...
OK: Fetched 5 recent documents
    First: Report.docx

============================================================
SUMMARY
============================================================
SUCCESS: All tests passed!

Next steps:
1. Start server: venv\Scripts\python.exe src\server.py
2. Configure Claude Desktop
3. Test with Claude
============================================================
```

---

## 📝 Quick Command Reference

### **1. Get Fresh Token**
```
Visit: https://developer.microsoft.com/graph/graph-explorer
Profile → Access token → Copy
```

### **2. Update .env**
```bash
notepad .env
# Replace line 7 with new token
```

### **3. Test Setup**
```bash
cd c:\Users\demba\Desktop\M365connect\M365-custom-MCP
venv\Scripts\python.exe test_simple.py
```

### **4. Configure Claude Desktop**
Edit: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "m365-student": {
      "command": "c:\\Users\\demba\\Desktop\\M365connect\\M365-custom-MCP\\venv\\Scripts\\python.exe",
      "args": ["c:\\Users\\demba\\Desktop\\M365connect\\M365-custom-MCP\\src\\server.py"],
      "env": {
        "GRAPH_ACCESS_TOKEN": "paste-your-FRESH-token-here",
        "GRAPH_API_URL": "https://graph.microsoft.com/v1.0",
        "LOG_LEVEL": "INFO"
      }
    }
  }
}
```

**CRITICAL:**
- Use **full paths** with **double backslashes** `\\`
- Use `venv\\Scripts\\python.exe` (not just `python`)
- Add your **FRESH token** (same one from .env)

### **5. Test with Claude**
1. Restart Claude Desktop (completely quit and reopen)
2. Check for MCP server icon in status bar
3. Ask: "Show me my recent documents using the m365-student server"

---

## 🐛 Troubleshooting Checklist

| Issue | Check | Fix |
|-------|-------|-----|
| ❌ Token expired | Token age | Get fresh token (expires every 1 hour) |
| ❌ `srcserver.py` not found | Path format | Use `src/server.py` or `venv\Scripts\python.exe src\server.py` |
| ❌ `EOF while parsing` | Running wrong way | Don't run server directly; use `test_simple.py` |
| ❌ Claude doesn't see server | Config paths | Use full paths with `\\` in `claude_desktop_config.json` |
| ❌ Dependencies missing | Venv activated | Use `venv\Scripts\python.exe` directly |

---

## ⏰ Token Expiration Reminder

**Graph Explorer tokens expire every 1 hour!**

When you see `401 Unauthorized`:
1. Go to Graph Explorer
2. Get fresh token
3. Update BOTH:
   - `.env` file (for local testing)
   - `claude_desktop_config.json` (for Claude Desktop)
4. Restart Claude Desktop

---

## 🎯 Your Current Status

Based on your test output:

- ✅ Environment configured correctly
- ✅ Dependencies installed
- ✅ Token found in .env
- ❌ **Token expired** ← FIX THIS NOW
- ⏸️  Server functions not tested (waiting for valid token)

**Next Action:** Get fresh token and test again!

---

## 📋 Complete Flow (Do This Now)

```bash
# 1. Get fresh token from Graph Explorer
# https://developer.microsoft.com/graph/graph-explorer

# 2. Update .env
notepad .env
# Replace line 7 with NEW token

# 3. Test
cd c:\Users\demba\Desktop\M365connect\M365-custom-MCP
venv\Scripts\python.exe test_simple.py

# 4. If tests pass, configure Claude Desktop
notepad %APPDATA%\Claude\claude_desktop_config.json
# Add config from above (with FRESH token)

# 5. Restart Claude Desktop

# 6. Test: "Show my recent documents using m365-student"
```

---

## ✅ Success Criteria

You'll know it's working when:

1. ✅ `test_simple.py` shows "SUCCESS: All tests passed!"
2. ✅ Claude Desktop shows m365-student server connected
3. ✅ Claude can list your actual documents when asked

---

**Bottom Line:** Your setup is correct! Just refresh the token and you're good to go. 🚀
