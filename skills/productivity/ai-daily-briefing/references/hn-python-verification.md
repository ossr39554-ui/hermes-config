# HN Firebase API — Python 批量核实脚本

## 背景

本 session 发现：用 `execute_code` 的 Python 通过 urllib 直接调 Firebase API，比 browser 逐个点开 HN 帖子更高效、更准确。适合在列表页发现可疑 AI 文章后，批量核实时间戳。

## 核心代码模板

```python
import urllib.request
import json
from datetime import datetime, timezone, timedelta

beijing_tz = timezone(timedelta(hours=8))

# 报告窗口（昨天 8:00 ~ 今天 8:00 北京时间）
report_start = datetime(2026, 5, 6, 0, 0, 0, tzinfo=beijing_tz)
report_end = datetime(2026, 5, 7, 8, 0, 0, tzinfo=beijing_tz)

# 获取 HN Top Stories IDs
url = "https://hacker-news.firebaseio.com/v0/topstories.json"
with urllib.request.urlopen(url) as response:
    ids = json.loads(response.read().decode())

# 检查前 100 条中 AI 相关且在时间范围内的文章
ai_keywords = ['anthropic', 'claude', 'openai', 'gpt', 'spacex', 'x.ai', 'grok',
               'deepmind', 'gemini', 'ai model', 'ai agent', 'ai startup']

for story_id in ids[:100]:
    item_url = f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json"
    try:
        with urllib.request.urlopen(item_url, timeout=5) as response:
            item = json.loads(response.read().decode())

        title = item.get('title', '').lower()
        is_ai = any(kw in title for kw in ai_keywords)

        if 'time' in item:
            dt_utc = datetime.fromtimestamp(item['time'], tz=timezone.utc)
            dt_beijing = dt_utc.astimezone(beijing_tz)
            in_range = report_start <= dt_beijing <= report_end

            if is_ai and in_range:
                print(f"\nID: {story_id}")
                print(f"Title: {item.get('title')}")
                print(f"URL: {item.get('url')}")
                print(f"Time (Beijing): {dt_beijing}")
                print(f"Score: {item.get('score')}")
    except Exception as e:
        print(f"Error fetching {story_id}: {e}")
```

## 关键经验

1. **批量查比 browser 逐个点快**：Browser 点开 HN 帖子可能有延迟，Firebase API 直接拿时间戳
2. **北京时间换算必须用 timezone + astimezone**：不能用 UTC+8 简单加法，因为夏令时等问题
3. **HN Top Stories 有 500 条**：前 100 条基本覆盖当天热帖，但建议对可疑文章扩大范围
4. **URL 过滤不可靠**：有些 AI 文章 URL 里不带 AI 关键词（如 `anthropic.com/news/higher-limits-spacex`），必须用标题匹配
5. **score 高不一定在时间范围内**：比如 Chrome AI 静默安装文章 score=1656 但时间是 5 月 5 日，不在 5 月 6-7 窗口内

## 适用场景

- HN 列表页发现可疑 AI 热帖，需要确认是否在报告时间窗口
- 批量扫描前 50-100 条 HN 故事，找 AI 相关内容
- 核实 HN 摘要中看到但未点开核实的文章时间
