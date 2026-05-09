---
name: github-ai-tool-research
description: "Research and evaluate open-source AI tools on GitHub for a user's specific use case. Covers multi-term search strategy, repo health assessment, and synthesizing a recommendation table."
version: 1.0.0
author: Nous Research
license: MIT
metadata:
  hermes:
    tags: [GitHub, research, open-source, AI-tools, evaluation]
    triggers: [find open source tool, github project, look for, any project that does X, research AI tools, best open source, github alternatives]
    related_skills: []
---

# GitHub AI Tool Research

When a user asks to find an open-source tool on GitHub for a specific task, apply this skill systematically. The goal is not just listing repos — it's delivering a judgment: what exists, how alive it is, how well it fits the user's constraints, and what the best path forward actually is.

## Trigger Conditions

This skill fires when the user:
- Asks to "find", "look for", or "research" an open-source tool or project on GitHub
- Mentions a specific capability (e.g., "email AI classification", "auto-sort emails with LLM")
- Asks to "compare" or "evaluate" existing solutions
- Provides links to repos and asks for a second opinion or additional options

## Workflow

### Step 1: Decompose the query

Extract from the user's request:
- **Target capability**: what the tool should do (e.g., "classify emails using AI")
- **Constraints**: specific email providers (Gmail, Apple Mail/iCloud/IMAP), LLM provider preference (MiniMax, OpenAI, etc.), self-hosted vs hosted, budget constraints
- **Platform**: macOS/CLI context, terminal-preferred vs any

These constraints matter enormously — a repo that only supports Gemini API is a non-starter for a MiniMax user.

### Step 2: Multi-term search strategy

Run 4-8 parallel searches with different angles. Vary the search terms — not just the obvious one:

```
# Capability + stack variations
email AI classification LLM python
email triage AI agent
email auto label LLM python
email inbox AI sort python

# IMAP-native approach (good for Apple Mail/iCloud)
imap AI email label python

# Agent/automation angle
personal email assistant LLM
email automation crewai langchain

# Topic pages (aggregated, higher signal)
github.com/topics/email-automation
github.com/topics/ai-agent

# "No results" is also data — try the opposite
gmail AI filter automation open source   # often 0 results, try broader
```

Use `browser_navigate` to `github.com/search?q={term}&type=repositories&s=stars&order=desc`.

### Step 3: Repo health assessment (for each candidate)

For every repo that looks promising, check:

| Signal | What to look for | Green flags | Red flags |
|--------|-----------------|-------------|-----------|
| Stars | top of search results | >500 | <50 |
| Last commit | commit history or repo header | <3 months ago | >1 year ago |
| Commit count | History link | >50 | <10 |
| Active issues | Issues tab | few, being addressed | many, stale |
| Forks | repo header | >20 | <5 |
| README quality | does it explain what it actually does? | clear install, clear features | vague, no docs |
| LLM provider | README or code | explicitly supports multiple | locked to one |
| Tech stack | language, dependencies | modern, maintained deps | abandoned deps (e.g. openai==0.28) |

**Critical**: the README description often overstates — always scroll to the actual README content via `browser_console` with `document.querySelector('.markdown-body')?.textContent?.slice(0, 3000)`.

### Step 4: Evaluate against user constraints

For each repo, answer:
- Does it support the user's email provider (Gmail, Apple Mail/IMAP)?
- Does it support the user's LLM provider (MiniMax/OpenAI-compatible)?
- Is it self-hostable?
- Is it actively maintained?
- What's the real deployment effort?

### Step 5: Synthesize the recommendation

Return a structured table with columns:
- **Repo name + link**
- **Stars / last commit / status**
- **What it actually does**
- **LLM support** (and how easily it can switch to MiniMax)
- **Email provider support**
- **Recommendation** (✅/⚠️/❌ with one-line reason)

Follow with:
1. **Best option if one exists**: specific repo + why it's the best fit
2. **Honest "nothing great" verdict**: if the space is sparse, say so clearly — don't pad with dead repos
3. **Alternative path**: if no ready-made solution fits, what should they build instead (and how long it would take)

## Pitfalls

- **n8n workflow template repos** are different from tool repos — they contain `.json` files that can be directly imported into n8n. When looking for automation workflows, search for repos with actual n8n workflow JSON files (e.g. `lucaswalter/n8n-ai-automations`). Download via raw GitHub URL: `https://raw.githubusercontent.com/{owner}/{repo}/main/{file}.json`.
- **Trust README claims over repo stars alone.** High-stars repos can be in maintenance mode; low-stars repos can be fresh and perfectly functional.
- **Last commit date is the most important signal** — a repo with 2000 stars but last commit 2 years ago is a dead project.
- **LLM provider lock-in is common.** Many repos hardcode OpenAI or Gemini calls and don't document how to swap providers. Check the actual code before recommending.
- **0 stars doesn't mean bad** — it can mean new or niche. Apply the other signals.
- **Don't recommend dead repos** even if they have decent stars. A repo with 500 stars and no commits in 2 years will cause more pain than no repo.
- **"2000+ templates" type repos** are often template aggregators, not focused tools — evaluate whether the specific capability actually exists in the template library, not just whether the template library exists.
- **n8n workflow catalog sites (e.g. n8nworkflows.xyz) may require login** to see template content — always verify you can actually access the workflow JSON before recommending it.
- **"template catalog" repos with hashed subdirectory names** are hard to navigate on GitHub — if the website requires login, the repo is less useful for quick wins.

## Output Format

Plain text, not markdown tables (Julian prefers concise, no markdown tables). Structure as:

```
## 查到的项目汇总

### ⭐ 真正值得关注的有这几个

---

**1. reponame**
链接
- 基本情况（stars / forks / commit历史）
- 优点
- 缺点
- 推荐理由

### 其余不推荐的原因
| 项目 | 问题 |

---

## 我的判断

[honest synthesis: best option, or "nothing great — here are two paths forward"]

[如果建议自己搭建]: 路径A / 路径B，each with one line on effort
```

## Reference Data

Session-specific research findings are stored in:
- `references/email-ai-classification-landscape.md` — findings from researching AI email classification tools for Julian (Gmail + Apple Mail/iCloud, MiniMax API preference)
