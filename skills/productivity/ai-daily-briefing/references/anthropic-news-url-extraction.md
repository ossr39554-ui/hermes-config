# Anthropic 新闻页 URL 提取方法

## 问题

Anthropic 新闻列表页（`anthropic.com/news`）的 `<a href>` 链接无法从 browser_console `document.querySelectorAll('a[href]')` 获取——返回空数组，因为链接是 JS 动态渲染的。`browser_click` 也能点进去（因为它通过 JS 事件触发），但无法从 DOM 提取真实 href。

另外，文章 slug 无法从标题猜出来——"Agents for financial services" 的 slug 实际上是 `finance-agents`，不是 `agents-for-financial-services`。

## 解决方法：用 Python curl 提取 slug

```python
import urllib.request, re

url = "https://www.anthropic.com/news"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
resp = urllib.request.urlopen(req, timeout=10).read().decode('utf-8')

# 提取所有 /news/ 下的真实 href
href_matches = re.findall(r'href="([^"]*news[^"]*)"', resp)
print(href_matches)
# 输出示例:
# ['/news', '/news/claude-opus-4-7', '/news/claude-design-anthropic-labs',
#  '/news/finance-agents', '/news/enterprise-ai-services-company', ...]
```

## 已知 slug 与标题对应关系

| 标题关键词 | slug |
|-----------|------|
| Agents for financial services | `finance-agents` |
| Building a new enterprise AI services company with Blackstone... | `enterprise-ai-services-company` |
| Claude Opus 4.7 | `claude-opus-4-7` |
| Introducing Claude Design by Anthropic Labs | `claude-design-anthropic-labs` |
| Claude for Creative Work | `claude-for-creative-work` |
| Anthropic names Theo Hourmouzis General Manager... | `theo-hourmouzis-general-manager-australia-new-zealand` |
| Project Glasswing | `glasswing` |

## 文章页 URL 构造

```
https://www.anthropic.com/news/<slug>
```

## 注意事项

- 列表页显示的日期（如 "May 5, 2026"）是真实发布日期，可直接用于判断是否在目标时间范围内
- Anthropic 新闻分类标签（Announcements / Product）在列表页有显示
- 如果 slug 未知，用上面的 Python 脚本跑一次，把感兴趣的文章标题片段和 slug 对照着记下来
