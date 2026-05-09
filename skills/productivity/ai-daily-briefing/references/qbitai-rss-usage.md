# 量子位 RSS 抓取指南（2026-05 实测）

## 核心结论

**首选工具：`https://www.qbitai.com/feed`（RSS feed）**

直接 curl 或 browser_navigate 这个 URL，返回结构化的 RSS XML，包含每篇文章的：
- `<title>` 标题
- `<link>` 完整 URL（格式 `https://www.qbitai.com/2026/05/{文章ID}.html`）
- `<pubDate>` 发布时间（GMT+0）
- `<category>` 分类标签
- `<description>` 摘要

## 为什么 RSS > 主页 HTML 解析

| 方法 | 问题 |
|------|------|
| curl + regex 主页 HTML | 页面 JS 渲染，curl 拿不到完整内容 |
| browser_navigate 首页 | 需要从混合列表中判断哪些是新文章 |
| **RSS feed** | 结构化数据，直接包含 pubDate，无需猜测 |

## 快速抓取命令

```bash
curl -sL "https://www.qbitai.com/feed" | python3 -c "
import sys, xml.etree.ElementTree as ET
ns = {'atom': 'http://www.w3.org/2005/Atom', 'content': 'http://purl.org/rss/1.0/modules/content/'}
root = ET.parse(sys.stdin).getroot()
for item in root.findall('channel/item')[:20]:
    title = item.find('title').text
    link = item.find('link').text
    pub = item.find('pubDate').text
    cats = [c.text for c in item.findall('category')]
    print(f'{pub[:16]} | {title[:60]} | {cats}')
"
```

## pubDate 时区处理

量子位 RSS 的 `<pubDate>` 是 RFC 2822 格式（GMT+0），如：
```
Sat, 09 May 2026 03:11:20 +0000
```

转换为北京时间：`+0000` 即 UTC，需要 +8 小时。
Python 处理：
```python
from email.utils import parsedate_to_datetime
dt_utc = parsedate_to_datetime(item.find('pubDate').text)
# 北京时间：
from datetime import timezone, timedelta
dt_bj = dt_utc.replace(tzinfo=timezone.utc).astimezone(timezone(timedelta(hours=8)))
```

## 判断文章是否在窗口内

报告窗口：`昨天 8:00 ~ 今天 8:00` 北京时间。

```python
from datetime import datetime, timezone, timedelta
bj_tz = timezone(timedelta(hours=8))
report_start = datetime(2026, 5, 8, 0, 0, 0, tzinfo=bj_tz)  # 昨天 0:00 北京
report_end   = datetime(2026, 5, 9, 8, 0, 0, tzinfo=bj_tz)  # 今天 8:00 北京

# 北京时间 0:00 = 前一天 UTC 16:00
# 所以如果 pubDate 是 2026-05-09 03:11:20 +0000 (UTC)
# 即北京时间 2026-05-09 11:11，超过窗口上限，跳过
```

## 注意事项

1. **不要用 `www.qbitai.com` 直接解析 HTML**：主页是 JS 渲染，curl 拿到的内容不完整
2. **RSS 每次最多返回 10-20 条最新文章**：足够覆盖日报窗口，但需要确认返回条数是否够用
3. **分类标签在 `<category>` 中**：可用 `Deepseek`、`Claude`、`OpenAI` 等标签过滤
4. **首页文章可能来自前几天**：量子位首页有轮播图，混合了新旧文章，RSS 是更干净的来源
