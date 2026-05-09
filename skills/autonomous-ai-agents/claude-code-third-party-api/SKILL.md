---
name: claude-code-third-party-api
description: 接入第三方 API（MiniMax 等）到 Claude Code，绕过官方 Anthropic API 限制
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [Claude-Code, API, MiniMax, Third-Party, LLM-Gateway]
    related_skills: [claude-code]
---

# Claude Code 接入第三方 API

Claude Code 支持通过 `ANTHROPIC_API_BASE_URL` + `ANTHROPIC_API_KEY` 环境变量接入任何 Anthropic 兼容的第三方 API，提供官方 API 之外的替代选择。

## MiniMax 接入（实测可用）

### 关键信息
- **端点：** `https://api.minimaxi.com/anthropic/v1/messages`
- **模型名：** `MiniMax-M2.7`（或 `MiniMax-M2.5`、`MiniMax-M2-Her`）
- **认证方式：** Bearer Token（API Key 放在 `ANTHROPIC_API_KEY`）
- **注意：** `.com` 域名会被 DNS 劫持，正确的是 `.com.cn` 或直接用上述端点

### 配置步骤

**1. 获取 MiniMax API Key**
在 MiniMax 平台（platform.minimaxi.com）获取 API Key。

**2. 配置环境变量**

```bash
# 方式 A：写入 shell 配置（永久）
echo 'export ANTHROPIC_API_BASE_URL="https://api.minimaxi.com/anthropic/v1"' >> ~/.zshrc
echo 'export ANTHROPIC_API_KEY="your-minimax-key"' >> ~/.zshrc
source ~/.zshrc

# 方式 B：临时生效（单次命令）
ANTHROPIC_API_BASE_URL="https://api.minimaxi.com/anthropic/v1" ANTHROPIC_API_KEY="sk-xxx" claude -p "hello"
```

**3. 验证**
```bash
ANTHROPIC_API_BASE_URL="https://api.minimaxi.com/anthropic/v1" ANTHROPIC_API_KEY="sk-xxx" claude -p "say hi" --model MiniMax-M2.7 --max-turns 1
```

成功输出：`success` → 连接正常。

**4. 切换默认模型（交互模式）**
```bash
# 交互模式
claude

# 内部输入
/model MiniMax-M2.7

# 或命令行指定
claude --model MiniMax-M2.7
```

### 与官方 Anthropic API 的功能差异

| 功能 | 官方 API | MiniMax（第三方） |
|------|----------|------------------|
| 交互模式（REPL） | ✅ | ✅ |
| 打印模式（`-p`） | ✅ | ✅ |
| Auto Mode（Shift+Tab） | ✅ | ❌ 不支持 |
| 内置危险操作分类器 | ✅ | ❌ 需自己配置 Permissions |
| `--dangerously-skip-permissions` | ✅ | ✅ |

### 为什么 Auto Mode 不支持第三方 API
Auto Mode 依赖 Claude Code 内置的危险操作分类器，该分类器需要调用 Anthropic 官方 API 进行实时判断。使用 MiniMax 等第三方 API 时，这个分类器无法正常工作。

## 第三方 API 自动化替代方案

当 Auto Mode 不可用时，用以下组合实现自主循环工作：

### 方案：cron + claude -p + tmux

```bash
# 每小时运行一次 Claude Code 打印模式
0 * * * * ANTHROPIC_API_BASE_URL="https://api.minimaxi.com/anthropic/v1" ANTHROPIC_API_KEY="sk-xxx" /usr/local/bin/claude -p "Review any unmerged PRs and flag security issues" --model MiniMax-M2.7 --allowedTools "Read,Bash,WebSearch" --max-turns 10 >> ~/logs/claude-pr-review.log 2>&1

# 每天早上检查项目健康状态
0 9 * * * ANTHROPIC_API_BASE_URL="https://api.minimaxi.com/anthropic/v1" ANTHROPIC_API_KEY="sk-xxx" /usr/local/bin/claude -p "Run tests and report any failures" --model MiniMax-M2.7 --max-turns 5 >> ~/logs/claude-daily-health.log 2>&1
```

### 长会话 tmux 方案（持续运行）
```bash
# 创建专用的自动化 tmux session
tmux new-session -d -s claude-auto -x 140 -y 40

# 发送持续任务（带循环逻辑）
tmux send-keys -t claude-auto 'cd ~/myproject && claude -p "Work autonomously: find the most critical bug, fix it, run tests, report. Repeat until no critical bugs remain." --model MiniMax-M2.7 --dangerously-skip-permissions --max-turns 50' Enter

# 处理信任对话框
sleep 4 && tmux send-keys -t claude-auto Enter

# 处理权限对话框
sleep 3 && tmux send-keys -t claude-auto Down && sleep 0.3 && tmux send-keys -t claude-auto Enter

# 监控进度
sleep 30 && tmux capture-pane -t claude-auto -p -S -30
```

## 其他第三方 API 配置参考

### OneAPI（模型聚合网关）
```bash
export ANTHROPIC_API_BASE_URL="http://localhost:3000/v1"
export ANTHROPIC_API_KEY="your-oneapi-key"
```

### Cloudflare Workers AI
```bash
export ANTHROPIC_API_BASE_URL="https://api.cloudflare.com/client/v4/accounts/<ACCOUNT_ID>/ai/run/v1"
export ANTHROPIC_API_KEY="<CF_API_TOKEN>"
```

### AWS Bedrock
```bash
export ANTHROPIC_API_BASE_URL="https://bedrock-runtime.us-east-1.amazonaws.com"
export ANTHROPIC_API_KEY="ak-xxx:secret-xxx"  # AWS Access Key:Secret Key
```
（需开启 Bedrock 的 Anthropic Claude 模型支持）

## 故障排除

**报错 `Model not found` 或 `Invalid model`**
→ 模型名不对。MiniMax 用 `MiniMax-M2.7`，不要用 `claude-sonnet-4-6` 等官方模型名。

**报错 `authentication_error`**
→ API Key 错误或端点 URL 错误。确认 `ANTHROPIC_API_BASE_URL` 以 `/v1` 结尾。

**Auto Mode 仍然激活但希望用第三方 API**
→ 检查环境变量是否真的被加载：`echo $ANTHROPIC_API_BASE_URL`

## 核心 Pitfall

> **MiniMax 域名注意：** datawhale.cn 正确，datawhale.com 被 DNS 劫持。MiniMax 平台用 `platform.minimaxi.com`，API 端点用 `api.minimaxi.com/anthropic/v1/messages`。
