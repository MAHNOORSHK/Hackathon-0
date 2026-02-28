#!/usr/bin/env python3
"""
Agent Skill: Process Needs_Action Folder

This script implements a simple agent skill that processes items in the Needs_Action folder.
In the Bronze tier, this simulates what Claude Code would do in higher tiers.

Usage:
- This skill can be called by Claude Code as an Agent Skill
- It processes files in /Needs_Action and creates corresponding Plan.md files
"""

import os
import sys
import time
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("agent_skill.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("AgentSkill")

def process_needs_action(vault_path: str):
    """
    Process all files in the Needs_Action folder
    
    Args:
        vault_path (str): Path to the Obsidian vault
        
    Returns:
        dict: Summary of processing results
    """
    vault = Path(vault_path).resolve()
    needs_action_dir = vault / "Needs_Action"
    plans_dir = vault / "Plans"
    
    # Create directories if they don't exist
    needs_action_dir.mkdir(parents=True, exist_ok=True)
    plans_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Processing Needs_Action folder: {needs_action_dir}")
    
    # Get all files in Needs_Action
    files = list(needs_action_dir.glob("*"))
    processed_count = 0
    created_plans = []
    
    for file_path in files:
        if file_path.is_file():
            try:
                # Read file content
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Create plan file
                plan_filename = f"PLAN_{file_path.stem}.md"
                plan_path = plans_dir / plan_filename
                
                # Create plan content
                plan_content = f"""---
created: {time.strftime('%Y-%m-%d %H:%M:%S')}
status: pending
---

## Task: Process {file_path.stem}

### Summary
Detected new item in Needs_Action folder.

### Steps
- [ ] Review item details
- [ ] Create appropriate response or action
- [ ] Move to Done when complete

### Details
{content[:500]}...

> Note: This is a Bronze tier implementation. In higher tiers, Claude Code would automatically generate detailed plans and execute actions.
"""
                
                # Write plan file
                with open(plan_path, 'w', encoding='utf-8') as f:
                    f.write(plan_content)
                
                logger.info(f"Created plan: {plan_path}")
                created_plans.append(str(plan_path))
                processed_count += 1
                
            except Exception as e:
                logger.error(f"Error processing {file_path}: {e}")
    
    # Update Dashboard
    update_dashboard(vault, processed_count)
    
    return {
        "processed": processed_count,
        "created_plans": created_plans,
        "timestamp": time.strftime('%Y-%m-%d %H:%M:%S')
    }

def update_dashboard(vault: Path, processed_count: int):
    """Update the Dashboard.md with current status"""
    dashboard_path = vault / "Dashboard.md"
    
    if not dashboard_path.exists():
        # Create initial dashboard if it doesn't exist
        dashboard_content = f"""# Dashboard

*Last updated: {time.strftime('%Y-%m-%d %H:%M:%S')}*

## Status Overview

- **Active Tasks**: {processed_count}
- **Pending Actions**: {processed_count}
- **Completed Today**: 0
- **Total Tasks**: {processed_count}

## Recent Activity

- [{time.strftime('%Y-%m-%d %H:%M:%S')}] Processed {processed_count} items from Needs_Action

## Quick Stats

| Metric | Value |
|--------|-------|
| Vault Size | {get_vault_size(vault)} KB |
| Files in Needs_Action | {len(list((vault / "Needs_Action").glob("*")))} |
| Files in Plans | {len(list((vault / "Plans").glob("*")))} |
| Files in Done | {len(list((vault / "Done").glob("*")))} |

> This is a Bronze tier implementation. In higher tiers, this dashboard would be auto-updated with real-time metrics.
"""
    else:
        # Update existing dashboard
        try:
            with open(dashboard_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Update status overview
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if line.startswith("- **Active Tasks**:"):
                    lines[i] = f"- **Active Tasks**: {processed_count}"
                elif line.startswith("- **Pending Actions**:"):
                    lines[i] = f"- **Pending Actions**: {processed_count}"
                elif line.startswith("- **Total Tasks**:"):
                    # Count total tasks (Needs_Action + Plans + Done)
                    needs_action_count = len(list((vault / "Needs_Action").glob("*")))
                    plans_count = len(list((vault / "Plans").glob("*")))
                    done_count = len(list((vault / "Done").glob("*")))
                    total_tasks = needs_action_count + plans_count + done_count
                    lines[i] = f"- **Total Tasks**: {total_tasks}"
            
            # Add recent activity
            activity_line = f"- [{time.strftime('%Y-%m-%d %H:%M:%S')}] Processed {processed_count} items from Needs_Action"
            activity_section_start = None
            for i, line in enumerate(lines):
                if line.startswith("## Recent Activity"):
                    activity_section_start = i + 2
                    break
            
            if activity_section_start is not None:
                lines.insert(activity_section_start, activity_line)
            
            # Update quick stats
            for i, line in enumerate(lines):
                if "| Files in Needs_Action |" in line:
                    count = len(list((vault / "Needs_Action").glob("*")))
                    lines[i] = f"| Files in Needs_Action | {count} |"
                elif "| Files in Plans |" in line:
                    count = len(list((vault / "Plans").glob("*")))
                    lines[i] = f"| Files in Plans | {count} |"
                elif "| Files in Done |" in line:
                    count = len(list((vault / "Done").glob("*")))
                    lines[i] = f"| Files in Done | {count} |"
            
            content = '\n'.join(lines)
            
            with open(dashboard_path, 'w', encoding='utf-8') as f:
                f.write(content)
                
        except Exception as e:
            logger.error(f"Error updating dashboard: {e}")
            # Fallback: create new dashboard
            dashboard_content = f"""# Dashboard

*Last updated: {time.strftime('%Y-%m-%d %H:%M:%S')}*

## Status Overview

- **Active Tasks**: {processed_count}
- **Pending Actions**: {processed_count}
- **Completed Today**: 0
- **Total Tasks**: {processed_count}

## Recent Activity

- [{time.strftime('%Y-%m-%d %H:%M:%S')}] Processed {processed_count} items from Needs_Action

## Quick Stats

| Metric | Value |
|--------|-------|
| Vault Size | {get_vault_size(vault)} KB |
| Files in Needs_Action | {len(list((vault / "Needs_Action").glob("*")))} |
| Files in Plans | {len(list((vault / "Plans").glob("*")))} |
| Files in Done | {len(list((vault / "Done").glob("*")))} |

> This is a Bronze tier implementation. In higher tiers, this dashboard would be auto-updated with real-time metrics.
"""
    
    # Write dashboard
    with open(dashboard_path, 'w', encoding='utf-8') as f:
        f.write(dashboard_content)

def get_vault_size(vault: Path) -> int:
    """Get approximate vault size in KB"""
    total_size = 0
    for path in vault.rglob('*'):
        if path.is_file():
            try:
                total_size += path.stat().st_size
            except:
                pass
    return total_size // 1024

def main():
    """Main entry point for the agent skill"""
    if len(sys.argv) < 2:
        print("Usage: python agent_skill_needs_action.py <vault_path>")
        sys.exit(1)
    
    vault_path = sys.argv[1]
    result = process_needs_action(vault_path)
    
    print(f"Processed {result['processed']} items")
    if result['created_plans']:
        print("Created plans:")
        for plan in result['created_plans']:
            print(f"  - {plan}")

if __name__ == "__main__":
    main()