#!/usr/bin/env python3
"""
LinkedIn Poster for AI Employee
Creates LinkedIn posts about business activities for the Silver tier.
This is a simplified version - in practice would use LinkedIn API.
"""
import os
import json
import time
from datetime import datetime
from pathlib import Path

# Configuration
VAULT_PATH = os.getenv('AI_EMPLOYEE_VAULT', r'C:\Users\Lenovo\silver-tier-gmail-employee')
UPDATES_PATH = os.path.join(VAULT_PATH, 'Updates')
SIGNALS_PATH = os.path.join(VAULT_PATH, 'Signals')
POSTED_LOG = os.path.join(VAULT_PATH, 'metadata', 'linkedin_posted.log')

# Ensure directories exist
os.makedirs(UPDATES_PATH, exist_ok=True)
os.makedirs(SIGNALS_PATH, exist_ok=True)
os.makedirs(os.path.dirname(POSTED_LOG), exist_ok=True)

def load_posted_log():
    """Load log of already posted items."""
    if os.path.exists(POSTED_LOG):
        try:
            with open(POSTED_LOG, 'r') as f:
                return set(line.strip() for line in f.readlines())
        except Exception:
            return set()
    return set()

def save_to_posted_log(item_id):
    """Add item ID to posted log."""
    try:
        with open(POSTED_LOG, 'a') as f:
            f.write(f"{item_id}\n")
    except Exception as e:
        print(f"Error saving to posted log: {e}")

def check_for_business_updates():
    """Check for business updates that should be posted to LinkedIn."""
    updates = []

    # Check Updates folder for business activity files
    if os.path.exists(UPDATES_PATH):
        for filename in os.listdir(UPDATES_PATH):
            if filename.endswith('.md') and not filename.startswith('.'):
                filepath = os.path.join(UPDATES_PATH, filename)
                # Check if we've already posted this
                if filename not in load_posted_log():
                    updates.append((filename, filepath))

    # Check Signals folder for business signals
    if os.path.exists(SIGNALS_PATH):
        for filename in os.listdir(SIGNALS_PATH):
            if filename.endswith('.md') and not filename.startswith('.'):
                filepath = os.path.join(SIGNALS_PATH, filename)
                # Check if we've already posted this
                if filename not in load_posted_log():
                    updates.append((filename, filepath))

    return updates

def create_linkedin_post(update_file, filepath):
    """Create a LinkedIn post based on the update file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Extract title and key points
        lines = content.split('\n')
        title = "Business Update"
        key_points = []

        # Try to extract from frontmatter or first lines
        for line in lines:
            if line.startswith('title:'):
                title = line.split(':', 1)[1].strip()
                break
            elif line.startswith('# '):
                title = line[2:].strip()
                break

        # Extract bullet points or key sentences
        for line in lines:
            if line.startswith('- ') or line.startswith('* '):
                key_points.append(line[2:].strip())
            elif 'revenue' in line.lower() or 'profit' in line.lower() or 'growth' in line.lower():
                if len(line.strip()) > 10:
                    key_points.append(line.strip())

        # Create LinkedIn post
        post_content = f"""🚀 {title}

{' '.join(key_points[:3]) if key_points else 'See latest business developments'}

#BusinessUpdate #Entrepreneurship #AIEmployee #Innovation

---
*Posted by AI Employee at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""

        # Save the post (in real implementation, this would go to LinkedIn API)
        post_filename = f"LINKEDIN_POST_{int(time.time())}_{hash(filepath) % 10000:04d}.md"
        post_path = os.path.join(VAULT_PATH, 'Done', post_filename)

        with open(post_path, 'w', encoding='utf-8') as f:
            f.write(post_content)

        print(f"Created LinkedIn post: {post_filename}")
        return True

    except Exception as e:
        print(f"Error creating LinkedIn post from {filepath}: {e}")
        return False

def main():
    """Main poster loop."""
    print("Starting LinkedIn Poster...")
    print(f"Vault path: {VAULT_PATH}")
    print(f"Checking for updates every 300 seconds (5 minutes)")

    while True:
        try:
            print(f"Checking for business updates at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}...")
            updates = check_for_business_updates()

            if updates:
                print(f"Found {len(updates)} new business update(s) to post")
                for filename, filepath in updates:
                    if create_linkedin_post(filename, filepath):
                        # Mark as posted
                        save_to_posted_log(filename)
                        print(f"Posted update: {filename}")
                    else:
                        print(f"Failed to post update: {filename}")
            else:
                print("No new business updates to post")

            # Wait 5 minutes before next check
            time.sleep(300)

        except KeyboardInterrupt:
            print("\nLinkedIn Poster stopped by user")
            break
        except Exception as e:
            print(f"Unexpected error in LinkedIn Poster: {e}")
            print("Retrying in 60 seconds...")
            time.sleep(60)

if __name__ == '__main__':
    main()