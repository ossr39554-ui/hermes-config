---
name: model-hub-research
category: research
description: Research free/cheap models on AI model aggregation platforms (OpenRouter, Groq, Together.ai, etc.) and compile structured markdown reports. Uses browser console + API fetch to bypass JS-rendered pages.
---

# Model Hub Research

Research free/cheap models on AI model aggregation platforms (OpenRouter, Groq, Together.ai, etc.) and compile structured reports.

## Trigger Conditions

- 用户问"现在有哪些免费/便宜的模型可以白嫖"
- 用户要求"帮我查一下 OpenRouter/Groq/Together.ai 上有哪些免费模型"
- 用户要求"汇总一份模型文档"且涉及模型价格/能力对比
- 用户要求"帮我找适合代码/数学/聊天的免费模型"

## Workflow

### Step 1: Identify the Platform's API

Many model hub pages are JS-rendered — `browser_navigate` will show an empty list. Use `browser_console` to call the platform's REST API directly.

**OpenRouter API pattern (most common):**
```
OpenRouter API base: https://openrouter.ai/api/v1
Models endpoint: https://openrouter.ai/api/v1/models
Query params: ?supported_parameters=capabilities&order=price_context__price_per_million_tokens&free=true
```

Execute in browser console:
```javascript
fetch('https://openrouter.ai/api/v1/models?supported_parameters=capabilities&order=price_context__price_per_million_tokens&free=true')
  .then(r => r.json())
  .then(d => {
    const free = (d.data || []).filter(m =>
      m.pricing && m.pricing.prompt === "0" && m.pricing.completion === "0"
    );
    return free.map(m => ({
      name: m.name,
      id: m.id,
      context: m.top_provider?.context_length || m.context_length,
      description: (m.description || '').substring(0, 300)
    }));
  })
```

**Filter for truly free models:** `pricing.prompt === "0" && pricing.completion === "0"`

**Context length field:** `top_provider.context_length` (not `context_window_tokens` directly)

**Modalities:** Check `architecture.input_modalities` and `architecture.output_modalities`

### Step 2: Fetch Individual Model Details (Optional)

```javascript
fetch('https://openrouter.ai/api/v1/models?q=<model-name>')
  .then(r => r.json())
  .then(d => d.data?.[0] || d)
```

### Step 3: Categorize Models

Group results by use case:
- **代码模型**: look for keywords like "coder", "code generation", "programming", "software engineering"
- **Chat模型**: general-purpose instruct models
- **数学/推理模型**: look for "reasoning", "thinking", "math", "agent"
- **多模态**: "VL", "vision", "multimodal" in name or description

### Step 4: Write Markdown Report

Standard sections:
1. 简要说明（平台、免费额度限制）
2. 代码模型推荐（表格：名称、ID、上下文、亮点）
3. Chat模型推荐
4. 数学/推理模型推荐
5. 多模态模型（可选）
6. 使用限制说明
7. 快速调用示例
8. 选型参考表

### Step 5: Save to Obsidian Vault

Target path format:
```
/Users/rosess/Documents/Obsidian Vault/Obsidian Vault/档案/2_Notes/技能-AI工具使用/00-deepseek 辅助学习/
```

Note: Paths with spaces work fine in `write_file`. Directory is auto-created.

## Pitfalls

- **JS-rendered pages**: Never use `browser_navigate` + `browser_snapshot` alone — the model list won't render. Always use `browser_console` fetch to hit the API.
- **Free filter**: Some models say "free" in the URL but have non-zero pricing. Always check `pricing.prompt === "0" && pricing.completion === "0"`.
- **Context length**: `context_window_tokens` at the top level may be null; always check `top_provider.context_length` or `context_length`.
- **Non-text models**: Some free models are music generation or OCR — filter by `architecture.modality` if needed (e.g., `text->text`).

## Output Format

Output is a markdown document, not JSON or a skill file. Tables preferred for model lists. Include OpenRouter model ID (e.g., `qwen/qwen3-coder:free`) as that's what goes in API calls.

## Platform-Specific Notes

### OpenRouter
- Free models: pricing = $0 for both prompt and completion
- Rate limits: 50 req/day for new users, 1000 req/day after buying ≥10 credits
- API: OpenAI-compatible — works with standard `openai` SDK
- Context lengths vary: from 32K to 1M+ tokens

### Groq
- Free tier available, Llama models common
- Low latency inference

### Together.ai
- Has free tier for various open-source models
- API pattern differs — check their docs if needed

## Skill Signals

This skill covers model discovery research tasks. Update when:
- New model hubs need to be added
- Platform API patterns change
- Free tier policies change significantly
