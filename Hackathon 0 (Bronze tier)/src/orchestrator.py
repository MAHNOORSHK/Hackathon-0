#!/usr/bin/env python3
"""
Orchestrator.py - Master process for the Personal AI Employee

This orchestrator handles:
- Folder watching (Needs_Action, Pending_Approval, Approved, Rejected)
- Triggering Qwen Code for processing (simulated in Bronze tier)
- Managing the workflow between different states
- Basic scheduling capabilities

Bronze Tier Implementation:
- Simulates Qwen Code processing by creating Plan.md files
- Updates Dashboard.md with current status
- Provides basic file movement functionality
"""

import os
import time
import logging
import sys
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("orchestrator.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("Orchestrator")

class VaultEventHandler(FileSystemEventHandler):
    """Handles file system events in the Obsidian vault"""
    
    def __init__(self, vault_path: Path, orchestrator):
        self.vault_path = vault_path
        self.orchestrator = orchestrator
    
    def on_created(self, event):
        if event.is_directory:
            return
        
        file_path = Path(event.src_path)
        relative_path = file_path.relative_to(self.vault_path)
        
        # Handle files in Needs_Action folder
        if relative_path.parts[0] == "Needs_Action":
            logger.info(f"New item detected in Needs_Action: {relative_path}")
            self.orchestrator.process_needs_action(file_path)
        
        # Handle files moved to Done folder
        elif relative_path.parts[0] == "Done":
            logger.info(f"Task completed: {relative_path}")
            self.orchestrator.update_dashboard()

class Orchestrator:
    """Main orchestrator class for the Personal AI Employee"""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path).resolve()
        self.observer = None
        self.running = False
        
        # Create necessary directories if they don't exist
        self._create_vault_structure()
        
        # Initialize dashboard
        self._create_initial_dashboard()
    
    def _create_vault_structure(self):
        """Create the basic vault structure required for Bronze tier"""
        folders = [
            "Inbox", "Needs_Action", "Done", "Plans", "Logs", 
            "Accounting", "Briefings", "Pending_Approval", 
            "Approved", "Rejected", "Invoices"
        ]
        
        for folder in folders:
            folder_path = self.vault_path / folder
            folder_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created folder: {folder_path}")
    
    def _create_initial_dashboard(self):
        """Create initial Dashboard.md with template"""
        dashboard_content = f"""# Dashboard

*Last updated: {time.strftime('%Y-%m-%d %H:%M:%S')}*

## Status Overview

- **Active Tasks**: 0
- **Pending Actions**: 0
- **Completed Today**: 0
- **Total Tasks**: 0

## Recent Activity

- [{time.strftime('%Y-%m-%d %H:%M:%S')}] Orchestrator started
- [{time.strftime('%Y-%m-%d %H:%M:%S')}] Bronze Tier initialized with Qwen Code

## Quick Stats

| Metric | Value |
|--------|-------|
| Vault Size | 0 KB |
| Files in Needs_Action | 0 |
| Files in Plans | 0 |
| Files in Done | 0 |

> This is a Bronze tier implementation using Qwen Code as the reasoning engine.
> In higher tiers, Qwen Code would automatically generate detailed plans and execute actions.
"""
        
        dashboard_path = self.vault_path / "Dashboard.md"
        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.write(dashboard_content)
        logger.info(f"Created initial dashboard: {dashboard_path}")
    
    def start_folder_watching(self):
        """Start watching the vault for file changes"""
        event_handler = VaultEventHandler(self.vault_path, self)
        self.observer = Observer()
        self.observer.schedule(event_handler, self.vault_path, recursive=True)
        self.observer.start()
        logger.info(f"Started folder watching for vault: {self.vault_path}")
    
    def process_needs_action(self, file_path: Path):
        """Process a new item in Needs_Action folder"""
        try:
            # Read the file content
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Log the detection
            logger.info(f"Processing Needs_Action item: {file_path.name}")
            
            # Create a Plan.md file (simulating Qwen Code processing)
            plan_file = self.vault_path / "Plans" / f"PLAN_{file_path.stem}.md"
            
            plan_content = f"""---
created: {time.strftime('%Y-%m-%d %H:%M:%S')}
status: pending
---

## Task: Process {file_path.stem}

### Summary
Detected new item in Needs_Action folder.

### Steps
- [ ] Review item details
- [ ] Determine required action
- [ ] Execute action
- [ ] Move to Done when complete

### Details
{content[:500]}...

> Note: This is a Bronze tier implementation using Qwen Code. In higher tiers, Qwen Code would automatically generate detailed plans and execute actions.

## Next Steps
1. Review this plan
2. Edit the plan as needed
3. Move the original file to /Done when complete
"""
            
            with open(plan_file, 'w', encoding='utf-8') as f:
                f.write(plan_content)
            
            logger.info(f"Created plan file: {plan_file}")
            
            # Update dashboard
            self.update_dashboard()
            
        except Exception as e:
            logger.error(f"Error processing Needs_Action item {file_path}: {e}")
    
    def update_dashboard(self):
        """Update the Dashboard.md with current status"""
        dashboard_path = self.vault_path / "Dashboard.md"
        
        try:
            # Count files in each directory
            needs_action_count = len(list((self.vault_path / "Needs_Action").glob("*")))
            plans_count = len(list((self.vault_path / "Plans").glob("*")))
            done_count = len(list((self.vault_path / "Done").glob("*")))
            total_tasks = needs_action_count + plans_count + done_count
            
            # Read current dashboard
            with open(dashboard_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Update status overview
            for i, line in enumerate(lines):
                if line.startswith("- **Active Tasks**:"):
                    lines[i] = f"- **Active Tasks**: {needs_action_count}\n"
                elif line.startswith("- **Pending Actions**:"):
                    lines[i] = f"- **Pending Actions**: {needs_action_count}\n"
                elif line.startswith("- **Completed Today**:"):
                    lines[i] = f"- **Completed Today**: {done_count}\n"
                elif line.startswith("- **Total Tasks**:"):
                    lines[i] = f"- **Total Tasks**: {total_tasks}\n"
                elif "| Files in Needs_Action |" in line:
                    lines[i] = f"| Files in Needs_Action | {needs_action_count} |\n"
                elif "| Files in Plans |" in line:
                    lines[i] = f"| Files in Plans | {plans_count} |\n"
                elif "| Files in Done |" in line:
                    lines[i] = f"| Files in Done | {done_count} |\n"
            
            # Add recent activity
            activity_line = f"- [{time.strftime('%Y-%m-%d %H:%M:%S')}] Updated dashboard"
            activity_section_start = None
            for i, line in enumerate(lines):
                if line.startswith("## Recent Activity"):
                    activity_section_start = i + 2
                    break
            
            if activity_section_start is not None:
                lines.insert(activity_section_start, activity_line)
            
            # Update last updated timestamp
            for i, line in enumerate(lines):
                if line.startswith("*Last updated:"):
                    lines[i] = f"*Last updated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n"
                    break
            
            # Write back to file
            with open(dashboard_path, 'w', encoding='utf-8') as f:
                f.writelines(lines)
                
            logger.info(f"Updated dashboard: {dashboard_path}")
            
        except Exception as e:
            logger.error(f"Error updating dashboard: {e}")
    
    def run(self):
        """Main run loop for the orchestrator"""
        self.running = True
        
        # Start folder watching
        self.start_folder_watching()
        
        logger.info("Orchestrator started. Press Ctrl+C to stop.")
        
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """Stop the orchestrator"""
        self.running = False
        if self.observer:
            self.observer.stop()
            self.observer.join()
        logger.info("Orchestrator stopped.")

def main():
    """Main entry point"""
    # Get vault path from environment or use default
    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')
    
    # Create orchestrator
    orchestrator = Orchestrator(vault_path)
    
    # Run orchestrator
    orchestrator.run()

if __name__ == "__main__":
    main()