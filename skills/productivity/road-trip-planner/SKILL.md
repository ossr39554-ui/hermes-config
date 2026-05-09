---
name: road-trip-planner
description: "Generate a full-day self-drive itinerary as a markdown file saved to ~/Downloads/. Covers attraction search, route calculation via Amap API, and formatted output."
version: 1.0.0
author: Hermes
metadata:
  hermes:
    tags: [day-trip, road-trip, itinerary, driving-directions, amap, china, guangdong]
    category: productivity
    requires_toolsets: [terminal, web]
---

# Day Trip Planner Skill

Generate a full-day self-drive itinerary as a markdown file, saved to `~/Downloads/`.

## When to Use

- User says: "plan a day trip", "一天游", "自驾游", "周边游", "周末去X玩一天"
- User provides: starting point, preferred direction (e.g., "佛山", "东莞", "顺德"), departure time, desired return time
- User wants: scenic spots + driving routes + timing + markdown output

## Workflow

### Step 1 — Clarify inputs (if not provided)

Ask the user:
- 出发地点？（起点坐标已知：石榴岗总站 113.339931, 23.085323）
- 想去的方向？（佛山/顺德/东莞/从化/清远/其他）
- 几点出发，几点前回到家？
- 有没有特定想去的景点？

### Step 2 — Select attractions

Search for attractions in the target city. Use web search for recent crowd/review info, then verify coordinates via Amap geocode API.

Common attraction sets:
- **佛山顺德**：祖庙、岭南天地、清晖园、逢筒水乡、南风古灶、梁园
- **东莞**：可园、下坝坊、虎门炮台、鸦片战争博物馆、银瓶山
- **从化**：生态设计小镇、流溪河森林公园、温泉

### Step 3 — Geocode all locations

Use Amap geocode API:
```bash
curl -s "https://restapi.amap.com/v3/geocode/geo?key=${AMAP_KEY}&address={景点名}&city={城市}&output=json"
```

### Step 4 — Calculate driving distances & times

Use Amap driving API:
```bash
curl -s "https://restapi.amap.com/v3/direction/driving?key=${AMAP_KEY}&origin={lon1},{lat1}&destination={lon2},{lat2}&output=json"
```

Parse: `route.paths[0].distance` (meters), `route.paths[0].duration` (seconds), `route.taxi_cost` (元).

Calculate every leg, including return to origin. Save responses to `/tmp/` JSON files to avoid pipelining issues with python3 -c.

### Step 5 — Build the itinerary

Assumptions:
- Morning departure: 09:00 (default if not specified)
- Add ~10–15 min buffer per leg for parking/navigation
- Typical visit durations:
  - 博物馆/纪念馆: 1.5–2h
  - 园林/公园: 1.5–2h
  - 老街/文创区: 2–4h
  - 古镇水乡: 2–3h

Verify total driving + visit time fits before return deadline. If not, trim lowest-priority stop.

### Step 6 — Output as markdown

Standard sections:
1. Header (出发地/时间/总里程/总驾车时长)
2. 行程总览 table (顺序 | 景点 | 特色 | 游览时长 | 到达时间 | 离开时间)
3. 逐段路线说明 (每段: 驾车时间/路程/停车建议)
4. 每个景点 detail block (地址/开放时间/门票/特色/小贴士)
5. 费用估算 table
6. 出行提醒
7. 景点坐标 table (for manual navigation)

Save to: `~/Downloads/{目的地}一日游规划.md`

## Amap API Quick Reference

**Current working key (Julian):** `708a6cf2a5b23192ff5059cd5d413cb6`

| Service | Endpoint | Status |
|---------|----------|--------|
| Geocode | `v3/geocode/geo` | ✅ Works |
| Reverse geocode | `v3/regeo` | ✅ Works |
| Driving | `v3/direction/driving` | ✅ Works |
| Transit | `v3/direction/transit` | ❌ Needs Web Service key + service enabled |

Key type note: JS API keys (from web embedding) may only support geocode/regeo/driving. Transit requires a separate "Web服务" type key with transit service enabled in the console.

## Known Coordinates (Julian's area)

| Place | Amap coordinates |
|-------|-----------------|
| 石榴岗总站 | 113.339931, 23.085323 |
| 佛山祖庙 | 113.112770, 23.035795 |
| 岭南天地 | 113.116275, 23.029927 |
| 清晖园 | 113.255086, 22.835613 |
| 逢筒水乡 | 113.176133, 23.228516 |
| 东莞可园 | 113.745132, 23.040035 |
| 下坝坊 | 113.733026, 23.024881 |
| 鸦片战争博物馆 | 113.660035, 22.824313 |

## Output Format Standards

- Use clean markdown tables, minimal emojis in body
- Include both driving time AND distance for each leg
- Always include 费用估算 and 出行提醒 sections
- Include coordinate table at the bottom for manual GPS input
- Save to `~/Downloads/` — never to arbitrary paths

## Pitfalls

- **Python -c with JSON parsing fails** — save API responses to `/tmp/` files first, then parse
- **Transit API returns INSUFFICIENT_PRIVILEGES** — wrong key type, use driving API only
- **Long API response truncated in terminal** — don't display full JSON, just extract needed fields
- **Amap daily quota (5000 calls)** — geocode + driving per trip uses ~10 calls, well within limit
