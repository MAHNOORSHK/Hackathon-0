# Personal AI Employee Hackathon - Project Context

## Project Overview

This is a **hackathon project** focused on building a "Personal AI Employee" (Digital FTE - Full-Time Equivalent) using **Claude Code** as the reasoning engine and **Obsidian** as the local knowledge base/dashboard. The architecture follows a **local-first, agent-driven, human-in-the-loop** approach.

### Core Concept

Build an autonomous AI agent that:
- Proactively manages personal and business affairs 24/7
- Uses **Claude Code** for reasoning and task execution
- Uses **Obsidian** (local Markdown) as the GUI and long-term memory
- Employs **Watcher scripts** (Python) to monitor Gmail, WhatsApp, filesystems
- Uses **MCP (Model Context Protocol)** servers for external actions (email, payments, browser automation)
- Implements the **"Ralph Wiggum" loop** pattern for persistent multi-step task completion

### Architecture Layers

```
┌─────────────────────────────────────────┐
│         EXTERNAL SOURCES                │
│   Gmail │ WhatsApp │ Bank APIs │ Files  │
└─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│         PERCEPTION LAYER (Watchers)     │
│   Gmail Watcher │ WhatsApp │ Finance    │
└─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│         OBSIDIAN VAULT (Memory)         │
│   /Needs_Action/ /Plans/ /Done/ /Logs/  │
│   Dashboard.md │ Company_Handbook.md    │
└─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│         REASONING LAYER (Claude Code)   │
│   Read → Think → Plan → Write → Approve │
└─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│         ACTION LAYER (MCP Servers)      │
│   Email MCP │ Browser MCP │ Payment MCP │
└─────────────────────────────────────────┘
```

## Key Files & Directories

| File/Directory | Purpose |
|----------------|---------|
| `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md` | **Main blueprint document** - Complete architectural guide, tutorials, templates, and hackathon requirements |
| `skills-lock.json` | Tracks installed Qwen skills (currently: `browsing-with-playwright`) |
| `.qwen/skills/` | Qwen skill configurations |
| `.qwen/skills/browsing-with-playwright/` | Playwright MCP browser automation skill |

## Obsidian Vault Structure (To Be Created)

Participants should create an Obsidian vault with this structure:

```
AI_Employee_Vault/
├── Dashboard.md              # Real-time status summary
├── Company_Handbook.md       # Rules of engagement
├── Business_Goals.md         # Q1/Q2 objectives & metrics
├── Inbox/                    # Raw incoming items
├── Needs_Action/             # Items requiring processing
├── Plans/                    # Task plans created by Claude
├── Pending_Approval/         # Awaiting human approval
├── Approved/                 # Approved actions ready to execute
├── Rejected/                 # Rejected actions
├── Done/                     # Completed tasks
├── Logs/                     # Audit logs (YYYY-MM-DD.json)
├── Accounting/               # Bank transactions, invoices
└── Briefings/                # CEO briefing reports
```

## Hackathon Tiers

| Tier | Requirements | Estimated Time |
|------|--------------|----------------|
| **Bronze** | Obsidian vault, 1 Watcher, Claude reading/writing, basic folder structure | 8-12 hours |
| **Silver** | 2+ Watchers, Plan.md generation, 1 MCP server, HITL workflow, scheduling | 20-30 hours |
| **Gold** | Full integration, Odoo accounting, social media integration, Ralph Wiggum loop, audit logging | 40+ hours |
| **Platinum** | Cloud deployment, Cloud+Local split, vault sync, 24/7 operation | 60+ hours |

## Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Claude Code | Active subscription | Reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base & GUI |
| Python | 3.13+ | Watcher scripts |
| Node.js | v24+ LTS | MCP servers |
| GitHub Desktop | Latest | Version control |

## Available Skills

### browsing-with-playwright

Browser automation via Playwright MCP for web scraping, form submission, and UI testing.

**Start Server:**
```bash
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh
```

**Stop Server:**
```bash
bash .qwen/skills/browsing-with-playwright/scripts/stop-server.sh
```

**Verify:**
```bash
python .qwen/skills/browsing-with-playwright/scripts/verify.py
```

See `.qwen/skills/browsing-with-playwright/SKILL.md` for full documentation.

## Development Patterns

### 1. Watcher Pattern

Lightweight Python scripts that monitor external sources and create action files:

```python
# All watchers follow this pattern
from pathlib import Path
from abc import ABC, abstractmethod

class BaseWatcher(ABC):
    def __init__(self, vault_path: str, check_interval: int = 60):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
    
    @abstractmethod
    def check_for_updates(self) -> list:
        pass
    
    @abstractmethod
    def create_action_file(self, item) -> Path:
        pass
```

### 2. Human-in-the-Loop (HITL)

For sensitive actions, Claude writes an approval request file instead of acting directly:

```markdown
# /Vault/Pending_Approval/PAYMENT_Client_A_2026-01-07.md
---
type: approval_request
action: payment
amount: 500.00
status: pending
---

Move to /Approved to proceed.
Move to /Rejected to cancel.
```

### 3. Ralph Wiggum Loop (Persistence)

A Stop hook pattern that keeps Claude working until tasks are complete by intercepting exit attempts and re-injecting prompts.

### 4. Process Management

Use **PM2** to keep watchers running 24/7:

```bash
npm install -g pm2
pm2 start gmail_watcher.py --interpreter python3
pm2 save
pm2 startup
```

## Security Principles

1. **Never store credentials in plain text** - Use environment variables or secrets managers
2. **Always implement dry-run mode** - Test without real actions
3. **Audit logging required** - Log every action to `/Vault/Logs/`
4. **HITL for sensitive actions** - Payments, new recipients, large amounts
5. **Local-first architecture** - Keep sensitive data on your machine

## Common Workflows

### Email Triage Flow
1. Gmail Watcher detects new important email
2. Creates `/Needs_Action/EMAIL_{id}.md`
3. Claude reads, drafts reply, saves to `/Pending_Approval/`
4. Human reviews, moves to `/Approved/`
5. Email MCP sends the reply
6. Files moved to `/Done/`, logged to `/Logs/`

### Monday Morning CEO Briefing
1. Scheduled task runs Sunday night
2. Claude reads `Business_Goals.md`, `Tasks/Done/`, `Bank_Transactions.md`
3. Generates briefing with: Revenue, Bottlenecks, Proactive Suggestions
4. Saves to `/Briefings/YYYY-MM-DD_Monday_Briefing.md`

## Learning Resources

- **Main Blueprint**: `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
- **Claude Code + Obsidian**: youtube.com/watch?v=sCIS05Qt79Y
- **Agent Skills**: platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- **MCP Quickstart**: modelcontextprotocol.io/quickstart
- **Playwright**: playwright.dev/python/docs/intro

## Meeting Schedule

**Weekly Research & Showcase**: Wednesdays at 10:00 PM PKT
- Zoom: https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1
- YouTube: https://www.youtube.com/@panaversity

## Submission Requirements

- GitHub repository with code and documentation
- README.md with setup instructions
- Demo video (5-10 minutes)
- Security disclosure document
- Submit form: https://forms.gle/JR9T1SJq5rmQyGkGA

## Notes for AI Assistants

When helping with this project:

1. **Reference the main blueprint** - The `.md` file contains detailed architecture and templates
2. **Follow security patterns** - Never suggest storing credentials in code
3. **Use HITL for sensitive actions** - Always require approval for payments, bulk sends
4. **Respect the folder structure** - Files move through: `Needs_Action` → `Plans` → `Pending_Approval` → `Approved` → `Done`
5. **Implement audit logging** - Every action should be logged
6. **Test with dry-run first** - Use `DRY_RUN=true` environment variable during development
