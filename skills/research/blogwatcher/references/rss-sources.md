# 优质中文 RSS 订阅源（2026-05-09 测试）

## ✅ 能直接用的

| 源 | RSS URL | 备注 |
|---|---|---|
| 36氪 | `https://36kr.com/feed` | 内容偏早期科技/创业 |
| 少数派 | `https://sspai.com/feed` | 工具/效率/数码，质量高 |
| 极客公园 | `https://www.geekpark.net/rss` | 科技产品/商业/AI |

## ❌ 不能用/需要特殊处理

| 源 | 原因 | 替代方案 |
|---|---|---|
| 虎嗅 | HTML 渲染，无法 RSS 抓取 | — |
| 钛媒体 | RSS 返回 503 | — |
| 知乎专栏 | `/rss` 需登录 | — |
| 即刻 | 需登录才能获取 RSS | — |
| 少数派专栏 | RSS 只覆盖官网，不含专栏文章 | — |
| CSDN | RSS 被禁 | — |
| 人人都是产品经理 | 403 禁止 | — |

## 加订方式

```bash
export PATH="$HOME/bin:$PATH"
blogwatcher-cli add "源名" "RSS_URL"
blogwatcher-cli scan
blogwatcher-cli articles
```

## blogwatcher 安装（macOS ARM）

```bash
mkdir -p ~/bin
curl -sL https://github.com/JulienTant/blogwatcher-cli/releases/latest/download/blogwatcher-cli_darwin_arm64.tar.gz | tar xz -C ~/bin blogwatcher-cli
export PATH="$HOME/bin:$PATH"
```

安装后用 `blogwatcher-cli blogs` 查看已订阅源。
