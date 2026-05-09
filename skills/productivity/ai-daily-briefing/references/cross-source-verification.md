# 多源交叉核实实战指南

本文档记录多源交叉证实的实战模式和判断标准。

## 核心原则

"2+ 独立来源交叉证实"不是指两个新闻网站报道了同一件事，而是指：
1. 至少有一个来源是原始发布（公司官网、官方博客、监管文件）
2. 其他来源是独立采编的报道
3. 事实细节在多个来源中一致

## 典型场景：科技公司裁员/重大业务公告

**最佳实践案例（2026-05-07 Cloudflare 裁员）：**

| 来源 | 角色 | 证据 |
|------|------|------|
| Reuters | 原始报道（独家） | 公司向 Reuters 独家确认了裁员数字（1100人，约20%）和AI流量数据（+600%） |
| The Verge | 独立媒体引用 | 页面时间戳 5:41 AM GMT+8 = 北京时间 5月7日 21:41，在日报窗口范围内 |
| HN | 社区讨论 | 同一事件在 HN 出现，394 points，说明是行业内重要新闻 |
| Cloudflare Blog | 原始来源 | 无法直接访问（返回 Cloudflare 验证码墙），但上述三源已充分证实 |

**核实状态写法：**
```
✅ 核实状态：2+ 来源交叉证实
（Reuters 独家报道 + The Verge 引用 + HN 讨论）
```

## 时间换算标准

| 页面显示 | 时区 | 北京时间 | 是否在窗口内 |
|----------|------|----------|-------------|
| 3:55 AM GMT+8 | GMT+8 | 5月7日 11:55 | ✅ |
| 5:41 AM GMT+8 | GMT+8 | 5月7日 21:41 | ✅ |
| 7:59 AM GMT+8 | GMT+8 | 5月7日 15:59 | ✅（接近边界） |
| 7:30 AM GMT+8 | GMT+8 | 5月7日 15:30 | ✅ |
| 6:49 AM GMT+8 | GMT+8 | 5月7日 14:49 | ✅ |

**判断规则：**
- GMT+8 时间 > 8:00 AM → 在 5月7日 8:00 北京时间窗口之后 → ✅
- GMT+8 时间 ≤ 8:00 AM → 在 5月7日 8:00 北京时间窗口之前 → ❌

**日报窗口：** 每天 8:00 北京时间 = 前一天 0:00 GMT

## 无法访问原始来源时的处理

当公司官网/博客返回验证码墙或 404 时：

1. **先用 curl 测试**：有时报错是因为 Cloudflare 人机验证，browser 能过但 curl 不行
2. **找替代来源**：Reuters、Bloomberg、FT 等通讯社通常会直接引用公司声明
3. **HN 摘要参考**：HN 会抓取博客正文并在帖子里展示摘要，可以作为间接核实
4. **明确标注**：写「⚠️ [公司] 官方博客无法直接访问，内容基于 [媒体名] 报道」

## 量子位文章时间验证（Python 快速法）

```python
import subprocess, re

result = subprocess.run([
    'curl', '-s', '-L', '--max-time', '15',
    '-H', 'User-Agent: Mozilla/5.0',
    'https://www.qbitai.com/'
], capture_output=True, text=True, timeout=20)

content = result.stdout

# 提取所有文章 URL 和时间
articles = re.findall(
    r'href="(https://www\.qbitai\.com/2026/05/\d+\.html)"[^>]*>([^<]{5,100})<.*?(2026-\d{2}-\d{2}|\d{1,2}小时前)',
    content, re.DOTALL
)
for url, title, date in articles:
    if '05-07' in date or '05-08' in date or '21小时前' in date or '22小时前' in date:
        print(f"{date}: {title[:40]}: {url}")
```

## Reuters 作为公司公告来源

Reuters 商业科技版 (`reuters.com/business/technology`) 是科技公司财报、裁员、重大公告的首选原始来源。如果某科技公司在 Twitter/X 或官方博客之外最先向 Reuters 独家披露信息，应将 Reuters 视为该事实的原始来源。

**判断方法：** 如果 Reuters 报道中写"Company Name told Reuters..." 或 "According to a company spokesperson..."，这本身就是原始声明。

---

本文档为 ai-daily-briefing skill 的配套参考文件。
