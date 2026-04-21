# Silver Tier AI Employee (Gmail Focus)

This is a silver tier implementation of the AI Employee as described in the "Personal AI Employee Hackathon 0: Building Autonomous FTEs in 2026" document.

## Features

- **Gmail Watcher**: Monitors Gmail for important unread emails and creates action files in the `/Needs_Action` folder.
- **LinkedIn Poster**: Automatically posts business updates to LinkedIn (simulated by creating post files in `/Done`).
- **Filesystem Watcher**: Monitors the `/Inbox` folder for new files and creates action files.
- **Email MCP Server**: Provides an MCP server for sending emails via Gmail (to be used by Claude Code).
- **Human-in-the-Loop Approval**: Sensitive actions (like sending emails) require creating an approval request in `/Pending_Approval`.
- **Basic Scheduling**: The watchers can be scheduled to run via the operating system's task scheduler (cron on Linux/macOS, Task Scheduler on Windows).
- **Plan Generation**: Claude Code can be used with the Ralph Wiggum loop to create Plan.md files for processing action items.

## Directory Structure

```
silver-tier-gmail-employee/
├── Inbox/                  # Drop files here to be picked up by the Filesystem Watcher
├── Needs_Action/           # Action files created by watchers (to be processed by Claude)
├── Plans/                  # Claude creates plan files here for action items
├── Done/                   # Processed action files and LinkedIn posts
├── Pending_Approval/       # Approval requests for sensitive actions
├── Approved/               # Approved actions waiting to be executed
├── Accounting/             # For financial records (not fully implemented in silver tier)
├── Updates/                # Business updates for LinkedIn poster
├── Signals/                # Business signals for LinkedIn poster
├── In_Progress/            # Items currently being processed (claimed by move)
└── metadata/               # Internal state (processed IDs, tokens, etc.)
```

## Setup Instructions

### 1. Prerequisites

- [Claude Code](https://claude.ai/code) installed and configured
- Python 3.8+ installed
- [Obsidian](https://obsidian.md) installed (optional, for viewing the vault)
- A Google Cloud project with Gmail API enabled and OAuth 2.0 credentials downloaded

### 2. Install Dependencies

```bash
# Install the Model Context Protocol package for Python
pip install modelcontextprotocol

# Install Google API client libraries
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

### 3. Configure Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project or select an existing one
3. Enable the Gmail API
4. Create OAuth 2.0 Client ID credentials (Desktop app)
5. Download the credentials JSON file and save it as `credentials.json` in the project root (or set the `GMAIL_CREDENTIALS` environment variable to its path)

### 4. Configure Environment Variables

Create a `.env` file in the project root (or set environment variables):

```env
AI_EMPLOYEE_VAULT=C:/Users/Lenovo/silver-tier-gmail-employee
GMAIL_CREDENTIALS=C:/Users/Lenovo/silver-tier-gmail-employee/credentials.json
GMAIL_CHECK_INTERVAL=120   # seconds (default: 2 minutes)
FS_CHECK_INTERVAL=30       # seconds (default: 30 seconds)
```

### 5. First Run - Authenticate Gmail

Run the Gmail watcher once to authenticate:

```bash
python gmail_watcher.py
```

This will open a browser window for you to log in to Google and grant permissions. After authentication, a token will be saved in `metadata/gmail_token.json`.

### 6. Running the Watchers

For development, you can run each watcher in a separate terminal:

```bash
# Terminal 1: Gmail Watcher
python gmail_watcher.py

# Terminal 2: LinkedIn Poster
python linkedin_poster.py

# Terminal 3: Filesystem Watcher
python filesystem_watcher.py
```

For production, you can use a process manager like [PM2](https://pm2.iot.app/) or create scheduled tasks.

#### Using PM2 (Recommended)

```bash
# Install PM2 globally
npm install -g pm2

# Start the watchers
pm2 start gmail_watcher.py --interpreter python3
pm2 start linkedin_poster.py --interpreter python3
pm2 start filesystem_watcher.py --interpreter python3

# Save the process list to start on boot
pm2 save
pm2 startup
```

#### Using Windows Task Scheduler

Create a basic task for each watcher script that runs at login and repeats every 5 minutes.

### 7. Using Claude Code with the AI Employee

1. Start Claude Code in the vault directory:
   ```bash
   cd C:/Users/Lenovo/silver-tier-gmail-employee
   claude
   ```

2. Install the Ralph Wiggum skill (for autonomous looping):
   ```bash
   # In Claude Code, you can install skills via the CLI or use the provided command
   # The ralph-wiggum skill is built-in, but you can invoke it with:
   /ralph-loop "Process all files in /Needs_Action, move to /Done when complete" --completion-promise "TASK_COMPLETE" --max-iterations 10
   ```

3. When you see an action file in `/Needs_Action`, you can:
   - Move it to `/Plans` and ask Claude to create a plan for it
   - Or, create a plan directly by instructing Claude to process the file

4. For sensitive actions (like sending emails), Claude will create an approval request in `/Pending_Approval`. You must:
   - Review the request
   - Move it to `/Approved` to authorize the action
   - Then, Claude (via the email MCP server) will send the email and move the file to `/Done`

### 8. MCP Server Configuration

To use the email MCP server with Claude Code, add the following to your Claude Code settings (`settings.json`):

```json
{
  "mcpServers": {
    "email": {
      "command": "python",
      "args": ["C:/Users/Lenovo/silver-tier-gmail-employee/email_mcp_server.py"],
      "env": {
        "AI_EMPLOYEE_VAULT": "C:/Users/Lenovo/silver-tier-gmail-employee",
        "GMAIL_CREDENTIALS": "C:/Users/Lenovo/silver-tier-gmail-employee/credentials.json"
      }
    }
  }
}
```

Then, in Claude Code, you can use the `email` MCP server to send emails.

## Notes

- This implementation is for educational purposes and requires careful supervision.
- Always test with a secondary Gmail account before using your primary account.
- The LinkedIn poster is a simulation; in a real implementation, you would integrate with the LinkedIn API.
- The system is designed to be local-first; no data leaves your machine unless you explicitly authorize it via the approval workflow.

## Next Steps (Toward Gold Tier)

To advance to gold tier, consider:
- Adding a Finance Watcher for bank transactions
- Integrating with Odoo for accounting
- Adding Twitter/X and Facebook/Meta posters
- Implementing the full Ralph Wiggum loop with file-move completion detection
- Adding error recovery and comprehensive audit logging
- Setting up cloud deployment for 24/7 operation

---

*Last updated: 2026-04-18*"# AI-gmail-employee-" 
