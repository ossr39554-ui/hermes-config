---
name: profile-building
description: Collaborative Q&A sessions to build and refine user profile/memory files. Me asking questions, user answers, I update the right memory shard. Session-specific Q&A inventories go in references/.
triggers:
  - "完善" 
  - "review the conversation"
  - "一起梳理"
  - "你问我答"
  - memory review
  - "帮我看看记忆"
---

# Profile Building Skill

## Core Workflow

When the user wants to review, improve, or collaboratively build their profile/memory files:

### Step 1 — Locate the target
Identify the right memory system:
- **My memory**: `~/.hermes/memories/` (MEMORY.md + USER.md, simple 2-file structure)
- **Claude Code's memory**: `~/.claude/user/` (9 domain-sharded files: identity, lifestyle, social, consumption, learning, creative, career, wellness, relationships)

### Step 2 — Choose priority
Ask the user which domain/file they want to start with. Suggested order:
1. `identity.md` — core values, goals, bottom lines (highest leverage)
2. `career.md` — current projects, targets (e.g. "2万+" goal)
3. others by user preference

### Step 3 — Q&A Loop
For each file:
- Read the current content first
- Identify what's missing, vague, or outdated
- Ask ONE focused question at a time
- Wait for the answer, then update the file immediately
- Repeat until the file feels complete
- Move to next file

### Step 4 — Verify
After all files reviewed, open the folder in Finder so the user can visually confirm:
```bash
open ~/.claude/    # or open ~/.hermes/memories/
```

---

## Q&A Inventory Format

Each session's question list lives in:
`references/<date>-<topic>.md`

Format:
```markdown
## Session: 2026-04-30 — Claude Code Memory Review (incomplete)

### identity.md
- [x] Q1 asked: ...
- [x] A1: ...
- [ ] Q2: ... (pending)

### career.md
- [ ] Q1: ...
```

---

## Tips

- Start each Q&A with something open and low-stakes ("最近有什么变化吗？") before drilling into specifics
- If the user is tired, limit to 3-5 questions per session
- After updating a file, briefly confirm what changed: "已更新 xxx.md，增加了关于 yyy 的描述"
- Keep answers in user's own words — don't over-summarize or add AI-flavored polish

---

## Related
- `neat-freak`: end-of-session cleanup and sync for when files get stale
- `obsidian`: when profile data overlaps with Obsidian vault content
