# Email AI Classification — Open Source Landscape (May 2026)

Research done for Julian: Gmail + Apple Mail (iCloud/IMAP), MiniMax API preference.

## Finding: The Space Is Sparse

No mature, actively maintained open-source project does personal email AI classification with MiniMax compatibility. The landscape consists mostly of:
- Dead/abandoned hobby projects (< 50 stars, no commits in 1-3 years)
- Projects locked to a single LLM provider (Gemini or Llama only)
- Enterprise/customer-support-focused systems (not personal inbox use)

---

## Candidates Evaluated

### kaymen99/langgraph-email-automation
- URL: https://github.com/kaymen99/langgraph-email-automation
- 242 stars | 69 forks | 14 commits | last commit 2 years ago
- Stack: LangChain + LangGraph, Gmail API, RAG
- LLM: configurable via LangChain chat model — MiniMax-compatible with base URL swap
- Email: Gmail API
- Status: ⚠️ 2 years stale, but architecture is solid
- Verdict: Best candidate to adapt. LangChain handles provider abstraction cleanly.

### isaiahshall/Local-LLaMA-Email-Agent (LLEmail)
- URL: https://github.com/isaiahshall/Local-LLaMA-Email-Agent
- 12 stars | 2 forks | 4 commits
- Stack: Ollama LLaMA3, Gmail API, Python
- LLM: local Ollama only — needs call layer swap for MiniMax
- Email: Gmail only
- Status: ⚠️ Very early stage, no community validation
- Verdict: Code is tiny (one file LLEmail.py) — swap Ollama for MiniMax in ~30 min

### itsritikgoyal/AI-Gmail-Labeler
- URL: https://github.com/itsritikgoyal/AI-Gmail-Labeler
- 0 stars | 2 commits
- Stack: Gmail API, OpenAI, Python
- LLM: OpenAI only — `indent_classifier.py` is the LLM call to swap
- Email: Gmail only
- Status: ⚠️ Zero stars, no validation
- Verdict: Module structure is cleanest of all candidates. Swap API = done.

### neonetizen/club-digest
- URL: https://github.com/neonetizen/club-digest
- 3 stars | Gmail IMAP + Claude Haiku + Discord
- LLM: Claude Haiku (Anthropic)
- Output: Discord digest, not email labels — different use case
- Verdict: Concept interesting but not a classification tool for the inbox itself

### emretasss/AI-Workflow-Hub-2000-
- URL: https://github.com/emretasss/AI-Workflow-Hub-2000-
- 244 stars | 56 forks | 4 commits | last commit 4 months ago
- Claim: 2000+ n8n workflow templates including email automation
- Reality: Template library, not focused on AI email classification. No AI classification templates found.
- Website alegoai.com has 404s. README overstates scope.
- Verdict: ❌ Not a good fit despite high stars

---

## n8n Workflow Template Repos (⭐ Best Path)

These repos contain actual `.json` n8n workflow files that can be directly imported into n8n.

### lucaswalter/n8n-ai-automations ⭐ BEST
- URL: https://github.com/lucaswalter/n8n-ai-automations
- 1.5k stars | 433 forks | 40 commits | updated Mar 2026
- Contains **real downloadable `.json` n8n workflow files** — import directly into n8n
- Best file: `auto_repair_shop_gmail_agent.json`
  - Gmail Trigger (polls every minute for new emails)
  - Gemini 2.5 Pro via LangChain analyzes email content
  - Auto-replies with follow-up emails
  - Logs to Google Sheets (sender, subject, action taken)
- Direct download: `https://raw.githubusercontent.com/lucaswalter/n8n-ai-automations/main/auto_repair_shop_gmail_agent.json`
- Swap Gemini → MiniMax: replace `lmChatGoogleGemini` node with OpenAI Chat Model node, base URL = `https://api.minimaxi.chat/v1`
- Verdict: ✅ Best template for email AI classification use case

### nusquama/n8nworkflows.xyz
- URL: https://github.com/nusquama/n8nworkflows.xyz
- 2.3k stars | 610 forks | 41k commits | updated 3 days ago
- Web: https://n8nworkflows.xyz — 9758 n8n workflow template catalog
- Search "email classification" → 21 results
- Caveat: website requires n8n.io login to see template content
- Less immediately useful than lucaswalter for quick wins

### gyoridavid/ai_agents_az
- URL: https://github.com/gyoridavid/ai_agents_az
- 3.7k stars | 925 forks | 110 commits | active
- AI Agents A-Z YouTube channel配套（25+ episodes）
- Mostly content creation (TikTok, Instagram, short videos)
- Episode 2 = "daily digest agent" — useful AI summarization/triage pattern reference
- Not email-specific

---

## Dead / Not Recommended

| Repo | Stars | Last Commit | Issue |
|------|-------|-------------|-------|
| aomail-ai/aomail-app | 60 | 1 year ago | Only Gemini API, project stalled |
| 0xrushi/emailgenius | 32 | 3 years ago | Project dead, openai==0.28 deps |
| mplabs/spam-filter | 0 | very recent | Spam only, 0 stars |
| skalaliya/CrewAI-Agentic-Email | 2 | 7 months ago | 2 commits, no validation |

---

## Best Paths Forward for Julian

### Path A: Use n8n template + MiniMax (fastest, ~1 day)
- Download `auto_repair_shop_gmail_agent.json` from lucaswalter/n8n-ai-automations
- Import into n8n
- Replace Gemini node → OpenAI node pointing to `https://api.minimaxi.chat/v1`
- Configure Gmail credentials
- Done — fully functional email AI classification workflow

### Path B: Adapt existing script (1-2 days)
- Use `AI-Gmail-Labeler` or `Local-LLaMA-Email-Agent` as base
- Swap LLM call layer to MiniMax API (OpenAI-compatible endpoint)
- Works for: Gmail only (Apple Mail requires IMAP)

### Path C: Build fresh with n8n + MiniMax (~1 week)
- n8n has Gmail node + IMAP node + OpenAI-compatible node
- MiniMax API is OpenAI-compatible — just change base URL
- Most flexible, supports both Gmail and Apple Mail via IMAP

### Path D: Zero-build (immediate, costs money)
- Sanebox ($48/yr) or Clean Email
- No setup, works immediately, supports both Gmail and Apple Mail
- Trade-off: not open source, not self-controlled

---

## Key Technical Notes

### MiniMax as OpenAI replacement
MiniMax's API is compatible with OpenAI's SDK/format. In code:
```
base_url="https://api.minimaxi.com/v1"  # MiniMax international endpoint
model="MiniMax-Text-01"
```
n8n's built-in OpenAI node can point to this with just the base URL change.

### Apple Mail via IMAP
Apple Mail stores mail on iCloud — iCloud supports IMAP. Any IMAP-compatible tool works with Apple Mail. Credentials needed: iCloud app-specific password (appleid.apple.com → Security → App-Specific Passwords).

### Gmail IMAP
Gmail settings → See all settings → Forwarding and POP/IMAP → Enable IMAP.
App password required if 2FA is on.

### Downloading raw n8n workflow JSON files
Pattern: `https://raw.githubusercontent.com/{owner}/{repo}/main/{filename}.json`
Example: `https://raw.githubusercontent.com/lucaswalter/n8n-ai-automations/main/auto_repair_shop_gmail_agent.json`
