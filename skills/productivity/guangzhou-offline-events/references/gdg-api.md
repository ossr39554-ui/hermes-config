# GDG API 抓取方法

## 平台

- 真实平台：`gdg.community.dev`（Bevy 提供技术支撑）
- 原 `developers.google.com/community/gdg/guangzhou` 等 URL 都会 302 重定向到 Bevy 平台

## API 端点（curl 直连，无需 JS）

### 1. 搜索 GDG 活动（核心）

```
GET https://gdg.community.dev/api/search/
```

参数：
- `result_types=upcoming_event` — 只返回即将举行的活动
- `country_code=CN` — 限定中国
- `latitude=23.1290799&longitude=113.26436` — 广州坐标
- `order_by_proximity=true` — 按距离排序
- `proximity=3300` — 3300km 半径

完整 URL 示例：
```python
# 广州周边
url = "https://gdg.community.dev/api/search/?result_types=upcoming_event&country_code=CN&latitude=23.1290799&longitude=113.26436&order_by_proximity=true&proximity=3300"

# 深圳周边
url = "https://gdg.community.dev/api/search/?result_types=upcoming_event&country_code=CN&latitude=22.5431&longitude=114.0579&order_by_proximity=true&proximity=3300"

# 全球
url = "https://gdg.community.dev/api/search/?result_types=upcoming_event&order_by_proximity=true&proximity=3300"
```

### 2. 其他元数据 API

```
GET https://gdg.community.dev/api/event_type/          # 活动类型
GET https://gdg.community.dev/api/chapter_region/      # 章节地区
GET https://gdg.community.dev/api/event/tag/            # 活动标签
```

## 返回结构

```json
{
  "location": {
    "latitude": 23.1291,
    "longitude": 113.2644,
    "country_code": "CN",
    "country_name": "China",
    "city": "Guangzhou"
  },
  "results": [
    {
      "id": 118966,
      "title": "Build with AI 2026 -1",
      "description_short": "...",
      "chapter": {
        "id": 602,
        "title": "GDG Xiamen",
        "city": "Xiamen",
        "country": "CN",
        "state": "Fujian",
        "timezone": "Asia/Shanghai",
        "url": "https://gdg.community.dev/gdg-xiamen/"
      },
      "city": "Xiamen",
      "start_date": "2026-05-10T13:00:00+08:00",
      "url": "https://gdg.community.dev/events/details/google-gdg-xiamen-presents-build-with-ai-2026-1/",
      "event_type_title": "Workshop / hands-on session",
      "tags": ["AI", "Build with AI", ...]
    }
  ]
}
```

## 关键发现（2026-05 实测）

- 广州 GDG 活动：**0 个**（实测）
- 深圳 GDG 活动：**0 个**（实测）
- 中国区 GDG 活动共 24 个，分布在：厦门、福州、杭州、台北（6个）、高雄（3个）、台南（2个）、台中、桃园（2个）、马尼拉（2个）、河内（2个）、碧瑶、彰化

## Python 示例

```python
import subprocess, json

def curl(url, timeout=25):
    r = subprocess.run(['curl', '-s', '--max-time', '20', '-L',
                        '-A', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
                        url], capture_output=True, text=True, timeout=timeout)
    return r.stdout

china_url = 'https://gdg.community.dev/api/search/?result_types=upcoming_event&country_code=CN&latitude=23.1290799&longitude=113.26436&order_by_proximity=true&proximity=3300'
data = json.loads(curl(china_url))

for e in data['results']:
    print(e['city'], e['start_date'][:16], e['title'], e['url'])
```

## JS 渲染页面抓取方法（备用）

> 如果 API 不可用，可以用 browser_navigate + console 劫持 fetch 找到真实 API URL

1. `browser_navigate('https://gdg.community.dev/events/#/list')`
2. `browser_console` 执行以下代码劫持 fetch/XHR：
```js
const origFetch = window.fetch;
window.fetch = function(url, opts) {
  const u = typeof url === 'string' ? url : url.url;
  if (u && u.includes('api')) console.log('API call:', u);
  return origFetch.apply(window, arguments);
};
```
3. 在 Performance API 中找：`performance.getEntriesByType('resource')` 过滤 `type=fetch` 且 URL 含 `api`

GDG API 请求通过 Performance API 可见的特征：
- URL: `https://gdg.community.dev/api/search/?result_types=upcoming_event&...`
- `type: "fetch"`
- `transferSize: 10000+`（有数据返回）
