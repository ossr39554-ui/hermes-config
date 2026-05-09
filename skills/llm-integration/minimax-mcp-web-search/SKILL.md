---
name: minimax-mcp-web-search
description: MiniMax Token Plan MCP 配置与使用——让 Hermes Agent 通过 MiniMax MCP 实现联网搜索（web_search）和图片理解（understand_image）。触发条件：用户提到 MiniMax MCP、联网搜索配置、MCP web_search、Token Plan MCP 等。
---

# MiniMax Token Plan MCP

## 作用

MiniMax Token Plan MCP 提供两个专属工具：
- **web_search**：让模型联网搜索
- **understand_image**：让模型理解图片

接入 Hermes Agent 后，对话中模型可直接调用这些工具。

---

## 配置

### 环境要求

- uvx 已安装：`which uvx` 确认路径
- MiniMax Token Plan API Key（非按量付费 Key）

### 配置文件

`~/.hermes/config.yaml` 中的关键配置：

```yaml
toolsets:
  - hermes-cli
  - MiniMax

mcp_servers:
  MiniMax:
    command: /Users/rosess/.local/bin/uvx
    args:
      - minimax-coding-plan-mcp
      - -y
    env:
      MINIMAX_API_KEY: 你的TokenPlan_API_KEY
      MINIMAX_API_HOST: https://api.minimaxi.com
```

### 验证命令

```bash
# 检查 MCP 是否识别
hermes mcp list

# 测试连接
hermes mcp test MiniMax

# 检查工具是否加载
hermes tools list | grep MiniMax
```

---

## 使用方式

在 Hermes 对话中直接说：
- "搜一下 xxx"
- "帮我查一下 xxx"
- "这张图里有什么"（配图片）

模型会自动调用 `web_search` 或 `understand_image` 工具。

---

## 适用场景

- 需要实时信息（天气、新闻、活动等）
- 需要分析图片内容
- 需要 MiniMax 原生联网能力而非第三方搜索 API
