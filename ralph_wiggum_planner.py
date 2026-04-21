#!/usr/bin/env python3
"""
Ralph Wiggum Planner for AI Employee
Automatically generates plan files for action items in /Needs_Action
"""
import os
import time
import json
import shutil
from pathlib import Path
from datetime import datetime

# Configuration
VAULT_PATH = os.getenv('AI_EMPLOYEE_VAULT', r'C:\Users\Lenovo\silver-tier-gmail-employee')
NEEDS_ACTION_PATH = os.path.join(VAULT_PATH, 'Needs_Action')
PLANS_PATH = os.path.join(VAULT_PATH, 'Plans')
DONE_PATH = os.path.join(VAULT_PATH, 'Done')
PROCESSED_FILES_FILE = os.path.join(VAULT_PATH, 'metadata', 'ralph_wiggum_processed.json')
CHECK_INTERVAL = int(os.getenv('RALPH_CHECK_INTERVAL', '60'))  # seconds
MOVE_TO_DONE = os.getenv('RALPH_MOVE_TO_DONE', 'true').lower() == 'true'
PROCESS_TYPES = os.getenv('RALPH_PROCESS_TYPES', 'all').lower()  # all, gmail, filesystem

# Ensure directories exist
os.makedirs(NEEDS_ACTION_PATH, exist_ok=True)
os.makedirs(PLANS_PATH, exist_ok=True)
os.makedirs(DONE_PATH, exist_ok=True)
os.makedirs(os.path.dirname(PROCESSED_FILES_FILE), exist_ok=True)

def load_processed_files():
    """Load processed action files from file."""
    if os.path.exists(PROCESSED_FILES_FILE):
        try:
            with open(PROCESSED_FILES_FILE, 'r') as f:
                return set(json.load(f))
        except Exception:
            return set()
    return set()

def save_processed_files(processed_files):
    """Save processed action files to file."""
    try:
        with open(PROCESSED_FILES_FILE, 'w') as f:
            json.dump(list(processed_files), f, indent=2)
    except Exception as e:
        print(f"Error saving processed files: {e}")

def should_process_file(filename):
    """Determine if we should process a file based on type filters."""
    if PROCESS_TYPES == 'all':
        return True
    elif PROCESS_TYPES == 'gmail' and filename.startswith('GMAIL_'):
        return True
    elif PROCESS_TYPES == 'filesystem' and filename.startswith('FS_'):
        return True
    return False

def parse_gmail_action_file(filepath):
    """Parse a Gmail action file and extract metadata."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Extract frontmatter
        lines = content.split('\n')
        metadata = {}
        body_start = 0

        for i, line in enumerate(lines):
            if line.strip() == '---' and i > 0:  # End of frontmatter
                body_start = i + 1
                break
            elif ':' in line and line.strip().startswith('-') == False:
                key, value = line.split(':', 1)
                metadata[key.strip()] = value.strip()

        # Extract body (everything after frontmatter)
        body = '\n'.join(lines[body_start:]).strip()

        return {
            'type': 'gmail',
            'metadata': metadata,
            'body': body,
            'raw_content': content
        }
    except Exception as e:
        print(f"Error parsing Gmail action file {filepath}: {e}")
        return None

def parse_filesystem_action_file(filepath):
    """Parse a filesystem action file and extract metadata."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Extract frontmatter
        lines = content.split('\n')
        metadata = {}
        body_start = 0

        for i, line in enumerate(lines):
            if line.strip() == '---' and i > 0:  # End of frontmatter
                body_start = i + 1
                break
            elif ':' in line and line.strip().startswith('-') == False:
                key, value = line.split(':', 1)
                metadata[key.strip()] = value.strip()

        # Extract body (everything after frontmatter)
        body = '\n'.join(lines[body_start:]).strip()

        return {
            'type': 'filesystem',
            'metadata': metadata,
            'body': body,
            'raw_content': content
        }
    except Exception as e:
        print(f"Error parsing filesystem action file {filepath}: {e}")
        return None

def generate_plan_for_gmail(action_data, filename):
    """Generate a plan file for a Gmail action."""
    metadata = action_data['metadata']
    body = action_data['body']

    # Extract useful information
    sender = metadata.get('from', 'Unknown Sender')
    subject = metadata.get('subject', 'No Subject')
    date = metadata.get('date', '')
    gmail_id = metadata.get('gmail_id', '')

    # Create plan content
    plan_content = f"""# Plan for Processing: {subject}

## Source
- File: {filename}
- From: {sender}
- Subject: {subject}
- Date: {date}
- Gmail ID: {gmail_id}

## Objective
Process the email from {sender} regarding "{subject}".

## Steps
1. [ ] Read and understand the email content
2. [ ] Determine if any action is required
3. [ ] Extract key information and requests from the email
4. [ ] Create any necessary follow-up tasks or responses
5. [ ] Move the processed action file to /Done

## Details
- Sender: {sender}
- Subject: {subject}
- Date: {date}
- Gmail ID: {gmail_id}

**Email Body Preview:**
{body[:500]}{'...' if len(body) > 500 else ''}

## Action Items
- [ ] Analyze email for actionable requests
- [ ] Determine appropriate response or action needed
- [ ] If response needed, create approval request in /Pending_Approval
- [ ] If action required, create detailed plan or execute directly
- [ ] File or archive email appropriately after processing

## Completion Criteria
- [ ] Email fully processed and understood
- [ ] Any required actions identified and planned/executed
- [ ] Action file moved from /Needs_Action to /Done
- [ ] Follow-up items tracked if needed

## Estimated Time
10-30 minutes (depending on email complexity)

## Priority
Medium - Default priority for email processing
"""
    return plan_content

def generate_plan_for_filesystem(action_data, filename):
    """Generate a plan file for a filesystem action."""
    metadata = action_data['metadata']
    body = action_data['body']

    # Extract useful information
    source_file = metadata.get('source_file', 'Unknown File')
    file_size = metadata.get('file_size', 'Unknown Size')
    modified = metadata.get('modified', '')

    # Create plan content
    plan_content = f"""# Plan for Processing: {source_file}

## Source
- File: {filename}
- Source file: {source_file}
- File size: {file_size} bytes
- Last modified: {modified}

## Objective
Process the file "{source_file}" detected in the Inbox folder.

## Steps
1. [ ] Locate the source file: {source_file} in the Inbox folder
2. [ ] Review the content of the file
3. [ ] Determine what action, if any, is needed
4. [ ] Process the file according to its content and purpose
5. [ ] Move the processed action file to /Done
6. [ ] Optionally, move or archive the source file

## Details
- Source file: {source_file}
- File size: {file_size} bytes
- Last modified: {modified}

**File Content Preview:**
{body[:500]}{'...' if len(body) > 500 else ''}

## Action Items
- [ ] Check if {source_file} still exists in Inbox
- [ ] Read the full content to understand its purpose
- [ ] Determine if file needs to be processed, archived, or deleted
- [ ] If it's a task file, extract actionable items
- [ ] If it's reference material, file appropriately
- [ ] If it's outdated or temporary, consider deletion
- [ ] If it requires action, create plan or execute accordingly

## Completion Criteria
- [ ] Source file reviewed and appropriate action taken
- [ ] Action file moved from /Needs_Action to /Done
- [ ] Source file handled appropriately (kept, deleted, or archived)
- [ ] Any required actions from file content completed

## Estimated Time
5-15 minutes (depending on file complexity)

## Priority
Low-Medium - Default priority for filesystem items
"""
    return plan_content

def create_plan_file(action_data, original_filename):
    """Create a plan file based on action file data."""
    try:
        # Generate plan filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        plan_filename = f"PLAN_{timestamp}_{original_filename}"
        plan_filepath = os.path.join(PLANS_PATH, plan_filename)

        # Generate plan content based on type
        if action_data['type'] == 'gmail':
            plan_content = generate_plan_for_gmail(action_data, original_filename)
        elif action_data['type'] == 'filesystem':
            plan_content = generate_plan_for_filesystem(action_data, original_filename)
        else:
            # Generic fallback
            plan_content = f"""# Plan for Processing: {original_filename}

## Source
- File: {original_filename}

## Objective
Process the action item from {original_filename}.

## Steps
1. [ ] Review the action file content
2. [ ] Determine what action is needed
3. [ ] Process the item accordingly
4. [ ] Move the processed action file to /Done

## Details
{action_data['raw_content']}

## Action Items
- [ ] Analyze the action file for required actions
- [ ] Determine appropriate processing steps
- [ ] Execute or plan the necessary actions
- [ ] File or archive appropriately after processing

## Completion Criteria
- [ ] Action item fully processed
- [ ] Action file moved from /Needs_Action to /Done

## Estimated Time
Variable

## Priority
Medium
"""

        # Write the plan file
        with open(plan_filepath, 'w', encoding='utf-8') as f:
            f.write(plan_content)

        print(f"Created plan file: {plan_filename}")
        return True
    except Exception as e:
        print(f"Error creating plan file for {original_filename}: {e}")
        return False

def process_action_file(filename):
    """Process a single action file."""
    filepath = os.path.join(NEEDS_ACTION_PATH, filename)

    # Check if we should process this file type
    if not should_process_file(filename):
        return False

    # Parse the action file based on type
    action_data = None
    if filename.startswith('GMAIL_'):
        action_data = parse_gmail_action_file(filepath)
    elif filename.startswith('FS_'):
        action_data = parse_filesystem_action_file(filepath)

    if action_data is None:
        print(f"Could not parse action file: {filename}")
        return False

    # Create plan file
    success = create_plan_file(action_data, filename)

    if success and MOVE_TO_DONE:
        # Move the action file to Done
        try:
            dest_path = os.path.join(DONE_PATH, filename)
            shutil.move(filepath, dest_path)
            print(f"Moved action file to Done: {filename}")
        except Exception as e:
            print(f"Error moving action file {filename} to Done: {e}")
            # Don't mark as processed if move failed
            return False

    return success

def main():
    """Main Ralph Wiggum planner loop."""
    print("Starting Ralph Wiggum Planner...")
    print(f"Vault path: {VAULT_PATH}")
    print(f"Monitoring: {NEEDS_ACTION_PATH}")
    print(f"Creating plans in: {PLANS_PATH}")
    print(f"Check interval: {CHECK_INTERVAL} seconds")
    print(f"Move to Done: {MOVE_TO_DONE}")
    print(f"Process types: {PROCESS_TYPES}")

    # Load processed files
    processed_files = load_processed_files()
    print(f"Loaded {len(processed_files)} previously processed files")

    # Main loop
    iteration = 0
    while True:
        try:
            iteration += 1
            print(f"\n--- Iteration {iteration} at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---")

            # Scan for new action files
            if os.path.exists(NEEDS_ACTION_PATH):
                files = [f for f in os.listdir(NEEDS_ACTION_PATH)
                        if f.endswith('.md') and not f.startswith('~')]

                new_files = [f for f in files if f not in processed_files]

                if new_files:
                    print(f"Found {len(new_files)} new action file(s)")
                    for filename in new_files:
                        print(f"Processing: {filename}")
                        if process_action_file(filename):
                            processed_files.add(filename)
                            print(f"Successfully processed: {filename}")
                        else:
                            print(f"Failed to process: {filename}")

                    # Save processed files after batch
                    save_processed_files(processed_files)
                else:
                    print("No new action files found")
            else:
                print(f"Needs Action directory does not exist: {NEEDS_ACTION_PATH}")

            # Wait before next check
            print(f"Waiting {CHECK_INTERVAL} seconds before next check...")
            time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            print("\nRalph Wiggum Planner stopped by user")
            break
        except Exception as e:
            print(f"Unexpected error in Ralph Wiggum Planner: {e}")
            print(f"Retrying in {CHECK_INTERVAL} seconds...")
            time.sleep(CHECK_INTERVAL)

if __name__ == '__main__':
    main()