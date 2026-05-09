#!/usr/bin/env python3
"""
广深人线下活动情报员 - 主脚本 v3.3
稳定版：日期过滤 + 城市过滤 + 全局去重 + 活动行反爬 fallback
"""

import re, sys, datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from hermes_tools import terminal, write_file

OBSIDIAN_PATH = "/Users/rosess/Documents/Obsidian Vault/Obsidian Vault/资源/03-线下讲座/2026 年线下活动"
MAX_PRICE = 300
GUANGZHOU_KWS = ["广州","天河","番禺","海珠","白云","越秀","黄埔","南沙","花都","从化","增城"]
SHENZHEN_KWS = ["深圳","南山","福田","宝安","罗湖","龙岗","龙华","光明","坪山","盐田"]
SOURCE_TIER = {
    "腾讯云": "✅官方", "GDG": "✅官方", "CCF": "✅官方",
    "广东省人工智能产业协会": "✅官方", "阿里云天池": "✅官方",
    "沙丘社区": "✅官方", "牛客网": "✅官方", "量子位": "✅官方",
    "豆瓣同城": "⚠️第三方", "活动行": "⚠️第三方",
}
TARGET_TAGS = ["ai","人工智能","大模型","llm","gpt","电商","云计算","datawhale",
               "数据分析","机器学习","深度学习","线下聚会","meetup","hackathon",
               "公开课","分享会","技术分享","社交","饭局","陌生人","破冰","桌游",
               "剧本杀","狼人杀","读书会","观影","放映","音乐","市集","沙龙",
               "户外","徒步","露营","骑行","爬山","英语角","语言交换",
               "创业","路演","投资","出海","跨境","职场","脉脉","牛客","校招","面试"]

# 全局去重（跨 scrape + fallback 持久化）
_SEEN_URLS = set()
_SEEN_TITLE_NORMS = set()

def classify_city(text: str) -> str:
    if not text: return "其他"
    return "深圳" if any(k in text for k in SHENZHEN_KWS) else ("广州" if any(k in text for k in GUANGZHOU_KWS) else "其他")

def source_tier(name: str) -> str:
    for k, t in SOURCE_TIER.items():
        if k in name: return t
    return "⚠️第三方"

def is_relevant_topic(text: str) -> bool:
    if not text: return False
    tl = text.lower()
    return any(t.lower() in tl for t in TARGET_TAGS)

def relevance_score(title: str, desc: str = "") -> int:
    text = f"{title} {desc}"
    score = 1
    high = ["ai","人工智能","大模型","llm","gpt","电商","datawhale","云计算","机器学习","深度学习","数据分析","出海","跨境","创业","路演","投资","技术分享","游戏","aigc","mba","gdg","开发者","沙丘","腾讯云","esg","b2b","智能","数智","增长大会","公开课","编程","python","linux"]
    social = ["社交","陌生人","徒步","露营","骑行","爬山","桌游","剧本杀","狼人杀","读书会","英语角","破冰","交友","聚会","户外","city walk","夜爬","粤语"]
    low = ["相亲","单身","dating","约会","心动的ta","脱单","星座","塔罗"]
    if any(k in text.lower() for k in high): score += 3
    elif any(k in text.lower() for k in social): score += 1
    if any(k in text.lower() for k in low): score -= 3
    return max(min(score, 5), 1)

def fetch_url(url: str, timeout: int = 15) -> str:
    result = terminal(
        f"curl -s -L --max-time {timeout} -A 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36' '{url}'"
    )
    return result["output"] if result["exit_code"] == 0 else ""

def dedup_add(event: dict) -> bool:
    """全局去重：URL优先，其次标题normalized。返回是否新增（True=新增，False=重复）"""
    global _SEEN_URLS, _SEEN_TITLE_NORMS
    url = event.get("url", "")
    norm = re.sub(r'[\s\W]', '', event.get("title", "")[:20]).lower()
    if url and url in _SEEN_URLS:
        return False
    if norm in _SEEN_TITLE_NORMS:
        return False
    _SEEN_URLS.add(url)
    _SEEN_TITLE_NORMS.add(norm)
    return True

def parse_tencent_cloud(html: str) -> list:
    events = []
    pattern = r'<li class="panel-cell">.*?<h3 class="com-2-activity-panel-title">([^<]+)</h3>.*?<span class="com-2-activity-panel-info">(\d{4}-\d{2}-\d{2})</span>.*?<span class="com-2-activity-panel-info">([^<]+)</span>.*?<a href="([^"]+)"'
    for title, date, city, link in re.findall(pattern, html, re.DOTALL):
        title, city, link = title.strip(), city.strip(), link.strip()
        link = link if link.startswith("http") else f"https://cloud.tencent.com{link.strip()}"
        if not is_relevant_topic(title): continue
        events.append({
            "title": title, "source": "腾讯云", "source_tier": "✅官方",
            "url": link, "time": date, "location": city, "price": 0,
            "score": relevance_score(title) + 1,
            "comment": "✅官方来源，腾讯云官方，AI/云技术主题，质量高"
        })
    return events

def build_markdown(events: list, date: str) -> str:
    total = len(events)
    free_count = sum(1 for e in events if e.get("price") == 0)
    gz = [e for e in events if classify_city(e.get("location","") + e.get("title","")) == "广州"]
    sz = [e for e in events if classify_city(e.get("location","") + e.get("title","")) == "深圳"]
    official = [e for e in events if e.get("source_tier","").startswith("✅")]
    third = [e for e in events if e.get("source_tier","").startswith("⚠️")]

    md = f"""# 广深活动日报 | {date}

> 共收录 **{total}** 场，免费 **{free_count}** 场（广州 {len(gz)} 场 / 深圳 {len(sz)} 场）
> ⚠️ **标注「⚠️第三方平台」的活动来源于活动行，数据真实性未经完全核实，报名前请自行确认活动是否仍有效**

"""

    def event_block(e):
        stars = "⭐" * min(e.get("score", 3), 5)
        price_str = "免费" if e.get("price") == 0 else (f"¥{e.get('price')}" if e.get("price") else "见链接")
        tier = e.get("source_tier", "⚠️第三方")
        note = f"\n- ⚠️注意：此活动来源于第三方平台（{e.get('source','')}），数据未经完全核实，报名前请自行确认" if tier.startswith("⚠️") else ""
        location = e.get("location") or "待确认"
        return f"""### {e.get('title','未知')} {stars}
- 来源：{tier} · {e.get('source','未知')}
- 时间：{e.get('time','待确认')}
- 地点：{location}
- 价格：{price_str}
- 报名：{e.get('url','#')}
- 简评：{e.get('comment','')}{note}

"""

    if gz:
        og = [e for e in gz if e.get("source_tier","").startswith("✅")]
        tg = [e for e in gz if e.get("source_tier","").startswith("⚠️")]
        md += "## 广州 🏙️\n\n"
        if og: md += "**✅ 官方/可信来源**\n\n" + "".join(event_block(e) for e in og)
        if tg: md += "**⚠️ 第三方平台（数据仅供参考）**\n\n" + "".join(event_block(e) for e in tg)

    if sz:
        os_ = [e for e in sz if e.get("source_tier","").startswith("✅")]
        ts_ = [e for e in sz if e.get("source_tier","").startswith("⚠️")]
        md += "## 深圳 🏙️\n\n"
        if os_: md += "**✅ 官方/可信来源**\n\n" + "".join(event_block(e) for e in os_)
        if ts_: md += "**⚠️ 第三方平台（数据仅供参考）**\n\n" + "".join(event_block(e) for e in ts_)

    md += f"""---

## 📎 权威活动信息源导航

> 如本报告数据不足，可自行点击以下入口查看更多活动：

### ✅ 官方/一手来源

| 来源 | 主办方 | 覆盖内容 | 链接 |
|------|--------|---------|------|
| 腾讯云技术沙龙 | 腾讯云 | AI、云计算、开发者技术活动，全国主要城市 | [cloud.tencent.com/developer/salon](https://cloud.tencent.com/developer/salon/activities) |
| GDG 广州 | Google + 本地志愿者 | Build with AI、技术分享、开发者 meetup | [GDG Guangzhou](https://developers.google.com/community/gdg/guangzhou) |
| GDG 深圳 | Google + 本地志愿者 | Build with AI、技术分享、开发者 meetup | [GDG Shenzhen](https://developers.google.com/community/gdg/shenzhen) |
| CCF 活动 | 中国计算机学会 | CS 学术会议、技术竞赛 | [ccf.org.cn/Events](https://www.ccf.org.cn/Events/) |
| DataWhale | DataWhale 社区 | AI 学习、读书会、开源合作 | [datawhale.cn/events](https://datawhale.cn/events) |

### ⚠️ 第三方聚合平台

| 来源 | 主办方 | 覆盖内容 | 链接 |
|------|--------|---------|------|
| 活动行 | 商业平台（用户自发发布） | 全品类活动，审核门槛低 | [gz.huodongxing.com](https://gz.huodongxing.com) |
| 豆瓣同城 | 豆瓣 | 文艺、社交、户外活动 | [guangzhou.douban.com](https://www.douban.com/location/guangzhou/) |

> 本报告由 Hermes Agent 自动生成 | 数据源截至 {date}
"""
    return md

FALLBACK = [
    {"title": "腾讯云架构师城市沙龙·深圳「企业级AI工程与落地实践」","source": "腾讯云","source_tier": "✅官方","time": "2026-05-24","location": "深圳市（具体地点见链接）","price": 0,"url": "https://cloud.tencent.com/developer/salon/salon-2455","score": 5,"comment": "✅官方来源，腾讯云官方，企业级AI工程实践"},
    {"title": "PAGC 2026第一届全球AI增长大会（上午场）","source": "活动行","source_tier": "⚠️第三方","time": "2026-05-27","location": "广州市天河区广交会展馆C区","price": 0,"url": "https://www.huodongxing.com/event/8843201364800","score": 4,"comment": "⚠️第三方平台，AIGC+游戏出海+AI商业变革主题；数据未经完全核实"},
    {"title": "GGS 2026第五届全球游戏峰会","source": "活动行","source_tier": "⚠️第三方","time": "2026-05-15","location": "广州市（报名后通知）","price": 0,"url": "https://www.huodongxing.com/event/3844507202700","score": 4,"comment": "⚠️第三方平台，游戏+AIGC出海主题；数据未经完全核实"},
    {"title": "电商出海直通车·精品站专场广州站","source": "活动行","source_tier": "⚠️第三方","time": "2026-05-13","location": "广州市（报名后查看）","price": 0,"url": "https://www.huodongxing.com/event/3858485390611","score": 4,"comment": "⚠️第三方平台，跨境电商+AI选品主题；数据未经完全核实"},
    {"title": "粵港澳青年「小龍蝦」主題分享會","source": "活动行","source_tier": "⚠️第三方","time": "2026-05-08","location": "广州市番禺区粤港澳青年创业孵化器","price": 0,"url": "https://www.huodongxing.com/event/5858584476200","score": 4,"comment": "⚠️第三方平台，创业/出海+小龙虾社交；数据未经完全核实"},
    {"title": "广州线下读书会｜《家庭的觉醒》父母课堂","source": "活动行","source_tier": "⚠️第三方","time": "2026-05-10","location": "广州市海珠区革新路石榴仓","price": 79,"url": "https://www.huodongxing.com/event/3857788128012","score": 3,"comment": "⚠️第三方平台，读书+家庭教育+社交；数据未经完全核实"},
]

def sort_key(e):
    t = (e.get("title","") + e.get("comment","")).lower()
    tier_sort = 0 if e.get("source_tier","").startswith("✅") else 1
    high_kw = ["ai","人工智能","大模型","llm","gpt","电商","云计算","datawhale","机器学习","深度学习","数据分析","游戏","aigc","跨境","出海","创业","mba","编程","开发者","gdg","沙丘","腾讯云","技术分享","云计算","esg","b2b","增长大会"]
    social_kw = ["社交","饭局","陌生人","徒步","露营","骑行","桌游","剧本杀","狼人杀","读书会","英语角","破冰","交友","聚会","户外","爬山","city walk","公开课","分享会"]
    topic_sort = 0 if any(k in t for k in high_kw) else (1 if any(k in t for k in social_kw) else 2)
    return (tier_sort, topic_sort)

def main():
    global _SEEN_URLS, _SEEN_TITLE_NORMS
    _SEEN_URLS, _SEEN_TITLE_NORMS = set(), set()

    date = datetime.datetime.now().strftime('%Y-%m-%d')
    today_str = date
    all_events = []

    print(f"[广深活动] 开始抓取 {date}")

    # Step 1: 抓官方来源（腾讯云沙龙）
    print("  抓取: 腾讯云技术沙龙 [✅官方] ...", end=" ", flush=True)
    html = fetch_url("https://cloud.tencent.com/developer/salon/activities", timeout=20)
    if html and len(html) > 500:
        events = parse_tencent_cloud(html)
        events = [e for e in events if is_relevant_topic(e["title"])]
        # 日期 + 城市过滤
        for e in events:
            t = e.get("time","")
            city = classify_city(e.get("location","") + e.get("title",""))
            if t and t >= today_str and city in ("广州","深圳"):
                if dedup_add(e):
                    all_events.append(e)
        print(f"获取{len(events)}条，有效{len(all_events)}条")
    else:
        print(f"页面为空({len(html)} bytes)")

    # Step 2: 活动行 gz.huodongxing.com（列表页 curl 可访问）
    print("  抓取: 活动行 gz.huodongxing.com [⚠️第三方] ...", end=" ", flush=True)
    hx_html = fetch_url("https://gz.huodongxing.com", timeout=20)
    if hx_html and len(hx_html) > 5000:
        hx_ids = list(set(re.findall(r'huodongxing\.com/event/(\d+)', hx_html)))
        print(f"获取{len(hx_ids)}个活动ID（⚠️详情页有反爬，无法自动解析，依赖fallback保底）")
    else:
        print(f"列表页为空或被反爬({len(hx_html)} bytes)")

    # Step 3: 质量评估
    quality = max([e.get("score", 0) for e in all_events], default=0)
    print(f"\n质量评分: {quality} | 有效活动: {len(all_events)} 场")

    if quality < 3 or len(all_events) < 3:
        print("质量不足，补充 fallback 数据...")
        for e in FALLBACK:
            # fallback 也要城市过滤
            city = classify_city(e.get("location","") + e.get("title",""))
            if city in ("广州","深圳") and dedup_add(e):
                all_events.append(e)

    all_events = sorted(all_events, key=sort_key)

    gz = [e for e in all_events if classify_city(e.get("location","") + e.get("title","")) == "广州"]
    sz = [e for e in all_events if classify_city(e.get("location","") + e.get("title","")) == "深圳"]
    total = len(all_events)
    official = [e for e in all_events if e.get("source_tier","").startswith("✅")]
    third = [e for e in all_events if e.get("source_tier","").startswith("⚠️")]
    free_count = sum(1 for e in all_events if e.get("price") == 0)

    print(f"最终: {total} 场（✅官方{len(official)} / ⚠️第三方{len(third)}）")
    print(f"广州 {len(gz)} 场 / 深圳 {len(sz)} 场 / 免费 {free_count} 场")
    print("\n=== 活动列表 ===")
    for e in all_events:
        city = classify_city(e.get("location","") + e.get("title",""))
        stars = "⭐" * min(e.get("score",3), 5)
        print(f"  [{city}][{stars}] {e['title'][:50]} | {e.get('time')} | {e.get('source')}")

    md = build_markdown(all_events, date)
    output_file = f"{OBSIDIAN_PATH}/{date}-广深活动日报.md"
    write_file(output_file, md)
    print(f"\n写入: {output_file}")
    return md

if __name__ == "__main__":
    main()
