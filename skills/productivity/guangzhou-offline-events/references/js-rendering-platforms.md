# JS 渲染平台识别与应对策略

## 核心判断原则

**curl 返回 0 bytes 或 <500 bytes 页面 → 极大概率是 JS 渲染。不要反复重试，直接降级。**

在 `execute_code` 环境里，`hermes_tools` 模块可用（从 `/Users/rosess/.hermes/scripts/hermes_tools` 导入），terminal 命令可以直接使用。

## 已确认 JS 渲染平台（广州/深圳活动场景）

| 平台 | curl 表现 | 推荐工具 | 降级方案 |
|------|---------|---------|---------|
| 活动行 (`huodongxing.com`) | **列表页** curl 可返回 ID 列表；**详情页**有动态反爬，不可靠 | `browser_navigate`（列表）| 详情页 curl 有反爬，**不可靠**，见下方反爬详情 |
| 豆瓣同城 | JS 渲染，列表页无活动数据 | `browser_navigate` | 无 curl 降级方案 |
| DataWhale (`datawhale.cn/events`) | JS 渲染，curl 返回空 | `browser_navigate` | 无 curl 降级方案 |
| Founder Park | SSL EOF 错误，curl 完全无法连接 | `browser_navigate` | 无官方备用源 |
| 磨房网 | SSL EOF，curl 完全失败 | `browser_navigate` | 无降级 |

---

## 通用技能：从 JS 渲染 SPA 页面挖掘隐藏 API

> 适用场景：已知某网站是 JS 渲染，但 browser_navigate 只能看到框架无法提取数据。
> 核心思路：SPA 的数据必定通过 XHR/fetch 加载，通过 Performance API 可以枚举出来。

**步骤：**

1. `browser_navigate` 到目标页面的任意子路径（如 `/events/#/list` 而不是 `/events`）
2. `browser_console` 执行 Performance API 枚举：
```js
const entries = performance.getEntriesByType('resource');
const apiCalls = entries.filter(e =>
  e.initiatorType === 'fetch' &&
  (e.name.includes('api') || e.name.includes('event') || e.name.includes('chapter'))
);
apiCalls.forEach(e => console.log(e.name, e.transferSize));
```
3. 找到 `transferSize > 0` 的 fetch 请求——这些是有数据返回的真实 API
4. 用 curl 直接请求该 URL，验证是否返回 JSON

**GDG 案例（已验证）：**
- 目标：`developers.google.com/community/gdg/guangzhou` 重定向到 `gdg.community.dev`
- Performance API 找到：`https://gdg.community.dev/api/search/?result_types=upcoming_event&...`
- `type: "fetch"` + `transferSize: 12411` → 有数据返回 ✅
- curl 直连验证成功 → **无需 JS 渲染，直接 curl 即可**

**其他可用 Browser console 命令：**
```js
// 劫持 fetch 实时打印 API 调用
const origFetch = window.fetch;
window.fetch = function(url, opts) {
  const u = typeof url === 'string' ? url : url.url;
  if (u && u.includes('api')) console.log('API:', u);
  return origFetch.apply(window, arguments);
};
// 然后触发页面行为（点击、搜索等），console 会实时打印新 API 调用
```

---

## ⚠️ 活动行反爬机制（2026-05 实测重要发现）

**gz.huodongxing.com 列表页**：curl 可直接返回 HTML，能提取活动 ID 列表（35个 ID 可用），**这是稳定的**。

**huodongxing.com/event/{id} 详情页**：
- **结果不稳定**：同一 IP 第一次能访问，第二次返回空壳 HTML（`__INITIAL_STATE__` 为空）
- 之前认为"详情页嵌 JSON 可 curl 绕过"，但实测反爬是动态的（基于 IP/UA/请求频率），无法作为稳定方案
- 结论：**不要依赖 curl 获取活动行详情页内容**，即使并发也可能被 block

**当前推荐策略**：获取 ID 列表后 → 报告底部加信息源导航入口（可点击链接）→ 让用户自己点进去看

```python
# 列表页 curl 获取 ID（稳定）
hx_html = fetch_url("https://gz.huodongxing.com", timeout=20)
hx_ids = list(set(re.findall(r'huodongxing\\.com/event/(\\d+)', hx_html)))
# 不要逐个请求详情页（反爬不可靠）
# → 改为 fallback 静态数据 + 信息源导航
```

## curl 可用的平台（已验证）

| 平台 | curl 状态 | 抓取要点 |
|------|---------|---------|
| 腾讯云技术沙龙 | ✅ 可用 | 正则解析 HTML 卡片，`window.__INITIAL_STATE__` 里的时间戳是**错误的**，不要用 |
| 量子位 | ✅ 可用 | 活动页可用 curl |
| 沙丘社区 | ✅ 可用 | 简单正则 |
| 牛客网 | ✅ 可用 | 活动列表可用 curl |
| **GDG Bevy API** | ✅ 可用 | `gdg.community.dev/api/search/?...` curl 直连返回 JSON，无需 JS 渲染 |

## Fallback 触发条件

```python
today_str = datetime.datetime.now().strftime("%Y-%m-%d")

# 日期过滤（必须在主循环中做，不要最后才过滤）
upcoming, expired = [], []
for e in all_events:
    t = e.get("time","")
    if t and t >= today_str:
        upcoming.append(e)
    else:
        expired.append(e)
all_events = upcoming  # 只保留未来/今日活动

# 质量评估
scraped_quality = max([e.get("score", 0) for e in all_events], default=0)
if scraped_quality < 3 or len(all_events) < 3:
    # 补充 fallback 静态数据（同样须经日期+城市+去重三重过滤）
    all_events.extend(fallback_data)
```

**全局去重**（scrape 结果和 fallback 之间的重复）：
```python
_SEEN_URLS = set()
_SEEN_TITLE_NORMS = set()

def dedup_add(event):
    global _SEEN_URLS, _SEEN_TITLE_NORMS
    url = event.get("url","")
    norm = re.sub(r'[\s\W]', '', event.get("title","")[:20]).lower()
    if url and url in _SEEN_URLS: return False
    if norm in _SEEN_TITLE_NORMS: return False
    _SEEN_URLS.add(url); _SEEN_TITLE_NORMS.add(norm)
    return True
```
