---
name: movie-recommender
description: 抓取大陆/港澳正在上映及即将上映电影，整合多平台评分（豆瓣/IMDb/烂番茄/时光网），输出综合推荐报告到 Obsidian，支持每日和每周推送
triggers:
  cron_daily: "0 10 * * *"   # 每天 10:00 北京时间，与广州活动一起推送
  cron_weekly: "0 10 * * 1"  # 每周一 10:00 北京时间，汇总上周 + 本周前瞻
  keyword: ["电影日报", "本周电影", "有什么电影好看", "电影推荐"]
inputs:
  obsidian_path: /Users/rosess/Documents/Obsidian Vault/Obsidian Vault/档案/3_Resources/Movies
  obsidian_weekly_path: /Users/rosess/Documents/Obsidian Vault/Obsidian Vault/档案/3_Resources/Movies
  max_price: 300
---

# 电影推荐情报员

## 数据源清单（已验证 2026-04-23）

### P0 可靠（已验证可直接使用）

| 来源 | 工具 | URL | 用途 |
|------|------|-----|-----|
| **豆瓣正在热映（广州）** | curl 或 browser | `movie.douban.com/cinema/nowplaying/guangzhou/` | 电影列表 + 豆瓣评分（curl 可用，因服务器端渲染） |
| **豆瓣即将上映（广州）** | curl 或 browser | `movie.douban.com/cinema/later/guangzhou/` | 未来上映电影（curl 可用，但 HTML 结构特殊，需特殊解析方法，见下方） |
| **烂番茄搜索（英文）** | browser | `rottentomatoes.com/search/?search={英文名}` | RT 评分（必须用英文） |

### P1 可用（有条件）

| 来源 | 工具 | 说明 |
|------|------|------|
| **IMDb 搜索建议** | curl | `v2.sg.media-imdb.com/suggestion/x/{中文名}.json` 可获取 IMDb ID + 英文名，但评分是 JS 渲染，需 browser 工具访问评分页 |
| **豆瓣评分（第一批）** | browser snapshot | 第一批 11 部评分在初始快照可见（`listitem: "8.6"`），剩余 53 部需 JS console 或访问详情页 |
| **OMDb API** | curl | 免费 tier，每天 1000 次，同时返回 IMDb + RT + Metacritic 评分，**国内可直接访问**，见下方详解 |

**OMDb API（2026-04-23 验证可用，两步走流程）**

⚠️ **重要：不能用中文名直接搜 OMDb**，会返回 "Movie not found"。必须分两步：

**第一步：从 IMDb 建议 API 获取 IMDb ID**
```bash
curl -s "https://v2.sg.media-imdb.com/suggestion/x/{中文名_URL编码}.json"
# 返回: {"d":[{"l":"Project Hail Mary","id":"tt12042730","y":2026,...}]}
```

**第二步：用 IMDb ID 查询 OMDb**
```bash
curl -s "http://www.omdbapi.com/?i={IMDbID}&apikey=4a3b711b"
# 返回: {"imdbRating":"8.4","Ratings":[{"Source":"Rotten Tomatoes","Value":"94%"},{"Source":"Metacritic","Value":"77/100"}]}
```

```
Key: 4a3b711b（免费 tier，每天 1000 次）
Endpoint: http://www.omdbapi.com/?i={IMDbID}&apikey=4a3b711b
```

**两步走代码示例（Python）：**
```python
import subprocess, json, urllib.parse

def curl(url):
    r = subprocess.run(['curl', '-s', '--max-time', '20', '-A', 'Mozilla/5.0', url],
                      capture_output=True, text=True, timeout=25)
    return r.stdout

OMDB_KEY = '4a3b711b'
cn_title = '挽救计划'

# 第一步：IMDb 建议
encoded = urllib.parse.quote(cn_title)
sug = json.loads(curl(f'https://v2.sg.media-imdb.com/suggestion/x/{encoded}.json'))
best = sug['d'][0]  # 取第一个结果
imdb_id = best['id']  # 'tt12042730'
en_name = best['l']   # 'Project Hail Mary'

# 第二步：OMDb 查评分
omdb = json.loads(curl(f'http://www.omdbapi.com/?i={imdb_id}&apikey={OMDB_KEY}'))
# omdb['imdbRating'], omdb['Ratings']
```

**已知 OMDb 覆盖情况（实测 2026-04-23）：**
| 电影 | IMDb | RT | MC | 状态 |
|------|------|-----|-----|------|
| 挽救计划 | 8.4 | 94% | 77 | ✅ |
| 情感价值 | 7.7 | 95% | 86 | ✅ |
| 密探 | 7.2 | N/A | 91 | ✅ |
| 呼啸山庄 | 6.2 | 58% | 55 | ✅ |
| 我，许可 | N/A | N/A | N/A | ⚠️ IMDbID存在但OMDb查询失败 |
| 器子 | N/A | N/A | N/A | ⚠️ 收录但无评分 |
| 天才游戏 | — | — | — | ❌ 未收录 |

**⚠️ IMDb 建议 API 重大陷阱：结果可能张冠李戴（2026-05-03 实测）**

IMDb 建议 API 对中文片名的匹配质量参差不齐，**不能盲目取第一个结果**，必须用 Douban curl 解析出的 `data-director` 和 `data-actors` 交叉验证：

| 中文片名 | 错误匹配 | 正确 IMDb ID | 验证方法 |
|---------|---------|-------------|---------|
| 消失的人 | tt2267998 Gone Girl (2014) | 未知（2026中国片） | 导演：程伟豪；演员：郑恺/刘浩存 |
| 寒战1994 | tt0111225 Snowbound (1994 TV movie) | 未知（2026香港片） | 导演：梁乐民；演员：吴镇宇/梁家辉 |
| 飞驰人生3 | tt38035835 Pegasus 3 (2026) ✅ | tt38035835 | 中文名含"Pegasus"关键词，正确 |
| 寂静的朋友 | tt27811632 Silent Friend (2025) | tt27811632 ✅ | 演员：托尼·梁 → 验证正确 |
| Michael (巨星之路) | tt11378946 Michael (2026) ✅ | tt11378946 | 演员：Miles Teller/Jaafar Jackson |

**验证规则：**
1. 从 IMDb 建议 API 取第一个 `tt` 开头的 id
2. 用 Douban 的 `data-director` + `data-actors` 在 IMDb 建议结果中查找匹配
3. 匹配依据：演员/导演名字出现在 IMDb 结果的 `s`（stars）字段中
4. 国产/华语新片（2025-2026）命中率约 40-60%，好菜坞/欧洲片命中率 > 90%
5. 若验证失败，**不要用该 IMDb ID**，该电影的国际评分标记为"暂无"

**已知 OMDb 覆盖情况（实测 2026-04-23 + 2026-05-03）：**

当 browser 不可用时，curl 可以抓取豆瓣即将上映页面，但 HTML 结构与正在热映不同：

```python
import re

def parse_upcoming_by_curl(html):
    """解析豆瓣即将上映页面（curl 方式）"""
    # 电影链接在 <a href="https://movie.douban.com/subject/(\d+)/" class=""> 模式中
    movie_links = re.findall(r'<a href="https://movie\.douban\.com/subject/(\d+)/" class="">([^<]+)</a>', html)
    
    upcoming = []
    for mid, title in movie_links:
        # 找到标题后在附近 800 字符内查找数据
        idx = html.find(f'">{title}</a>')
        if idx < 0:
            continue
        chunk = html[idx:idx+800]
        
        # 日期：r'(\d{2}月\d{2}日)'
        date_match = re.search(r'(\d{2}月\d{2}日)', chunk)
        date = date_match.group(1) if date_match else 'N/A'
        
        # 所有 dt 字段：第1个是日期，第2个是类型，第3个是地区
        dt_items = re.findall(r'<li class="dt">([^<]+)</li>', chunk)
        mtype = dt_items[1].strip() if len(dt_items) > 1 else 'N/A'
        region = dt_items[2].strip() if len(dt_items) > 2 else 'N/A'
        
        # 想看人数：r'(\d+)\s*人想看'
        wish_match = re.search(r'(\d+)\s*人想看', chunk)
        wish = wish_match.group(1) if wish_match else '0'
        
        upcoming.append({
            'id': mid, 'title': title, 'date': date,
            'type': mtype, 'region': region, 'wish': wish
        })
    return upcoming
```

关键发现：
- 页面不是 JSON 数据，是服务端渲染的 HTML
- 电影标题在 `<a href="https://movie.douban.com/subject/..."` 中，class 属性为空字符串 `class=""`
- 数据字段在 `<li class="dt">` 中，不是 `data-*` 属性
- 需要在标题位置附近截取一段 HTML 再提取数据

### ⚠️ 必须用 browser 工具

| 来源 | 原因 |
|------|------|
| **烂番茄电影详情** | JS 渲染，curl 返回空 HTML |
| **豆瓣详情页** | 频繁触发验证码，browser 也常被重定向 |

### ❌ 不可用（国内环境）

| 来源 | 原因 |
|------|------|
| IMDb 评分（browser/curl 方式） | 被墙，browser 空白页 |
| IMDb free API | **已停止个人免费 API**（2024年），现在是纯商业产品，只走 AWS Data Exchange |
| Mtime 搜索 | `search.mtime.com` curl 返回数据格式不对，解析失败 |
| 猫眼主站 | 反爬，需 browser，但 browser 也经常触发验证码 |
| 淘票票 | 需登录 |
| Google/Bing 搜索 | Google 被墙，Bing 搜索结果页面 JS 渲染抓不到 |
| 豆瓣详情页 | 频繁重定向到验证页（"载入中..."） |

---

## 评分综合系数（降级保护）

### 归一化规则
- 豆瓣：分数 / 10
- IMDb：分数 / 10
- 烂番茄 Tomatometer：百分比 / 100
- 烂番茄观众评分：百分比 / 100
- 时光网：分数 / 10

### 降级权重表

| 可用平台数 | 豆瓣 | IMDb | 烂番茄 | 时光网 |
|-----------|------|------|--------|-------|
| 4平台 | 0.30 | 0.25 | 0.25 | 0.20 |
| 3平台 | 0.33 | 0.28 | 0.28 | 0.22 |
| 2平台 | 0.38 | 0.33 | 0.33 | — |
| 1平台 | 0.50 | 0.50 | — | — |
| 0平台 | 标记"暂无综合评分"，不参与排名 |

### 推荐指数换算（综合分 0-10 → 星级）

| 综合分范围 | 星级 | 说明 |
|-----------|------|------|
| 7.5 ~ 10 | ⭐⭐⭐⭐ | 强烈推荐 |
| 6.0 ~ 7.49 | ⭐⭐⭐ | 推荐 |
| 4.0 ~ 5.99 | ⭐⭐ | 可看可不看 |
| 2.0 ~ 3.99 | ⭐ | 建议跳过 |
| < 2.0 | 无 | 极不推荐 |

**⚠️ 注意：综合分是 10 分制，不是 5 分制。** 当前实际热映电影综合分最高约 8.3（我，许可），最低约 4.7（超级马力欧银河大电影）。不要把 8.3 映射成 5 星——那需要综合分 9.0 以上。

**Python 计算示例：**
```python
def calc_composite(douban, imdb, rt):
    sources = []
    if douban: sources.append(('douban', douban))
    if imdb: sources.append(('imdb', imdb))
    if rt: sources.append(('rt', rt / 10))  # RT 百分比转 /10
    n = len(sources)
    if n == 0: return None
    if n == 1: return sources[0][1]
    if n == 2:
        weights = {'douban': 0.38, 'imdb': 0.33, 'rt': 0.33}
        return sum(w * s for name, s in sources for w_name, w in weights.items() if name == w_name)
    if n == 3:
        weights = {'douban': 0.30, 'imdb': 0.25, 'rt': 0.25}
        return sum(w * s for name, s in sources for w_name, w in weights.items() if name == w_name)
    return douban

def stars(score):
    if score is None: return '暂无'
    if score >= 7.5: return '⭐⭐⭐⭐'
    if score >= 6.0: return '⭐⭐⭐'
    if score >= 4.0: return '⭐⭐'
    return '⭐'
```

---

## 抓取步骤

### 第一步：豆瓣热映（广州）— curl 优先，browser 补充

**推荐方法：curl 直连 + HTML 解析（2026-05-03 验证，分数完整）**

豆瓣热映页面是服务端渲染，curl 可直接拿到完整 HTML。最可靠的解析方式是提取 `<li id="{movie_id}" class="list-item" data-title="..." data-score="..." data-director="..." data-actors="..." data-duration="..." data-region="...">` 格式的 data-* 属性。

```python
import subprocess, re

def curl(url, timeout=25):
    r = subprocess.run(['curl', '-s', '--max-time', '20',
                        '-A', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
                        url], capture_output=True, text=True, timeout=timeout)
    return r.stdout

html = curl('https://movie.douban.com/cinema/nowplaying/guangzhou/')

blocks = re.findall(r'<li\s+id="(\d+)"\s+class="list-item"(.*?)</li>', html, re.DOTALL)
movies = []
for movie_id, block in blocks:
    data = {}
    for attr in ['data-title', 'data-score', 'data-star', 'data-release',
                  'data-duration', 'data-region', 'data-director', 'data-actors', 'data-votecount']:
        m = re.search(rf'{attr}="([^"]*)"', block)
        if m:
            data[attr.replace('data-', '')] = m.group(1)
    score = float(data['score']) if data.get('score') else None
    movies.append({'movie_id': movie_id, 'title': data.get('title', ''),
                   'score': score, 'director': data.get('director', ''),
                   'actors': data.get('actors', ''), 'duration': data.get('duration', ''),
                   'region': data.get('region', '')})
```

⚠️ **browser_console JS 方式已失效**：执行后 score 字段返回空字符串。评分不在 JS 对象中，而是渲染在 HTML 里作为 StaticText 节点。**不要用 JS 方式抓分数**，curl 解析 data-* 属性是更可靠的方法。

**browser 备选（仅用于"显示全部影片"展开）：**
- browser_snapshot 的列表中默认只显示约 14 部，点击"显示全部影片"按钮（`ref=e31`）不会真正加载全部数据，仍然只显示 14 部
- 豆瓣评分在 browser_snapshot 中作为 `StaticText "7.7"` 可见，但也只能看到这 14 部
- 因此**以 curl 解析结果为准**，browser 仅用于 RT 搜索

### 第二步：豆瓣即将上映（广州）

- `browser_navigate` → `movie.douban.com/cinema/later/guangzhou/`
- curl 解析：电影链接在 `<a href="https://movie.douban.com/subject/(\d+)/" class="">` 中；日期、类型、地区在 `<li class="dt">` 字段中；想看人数用 regex `(\d+)\s*人想看` 提取
- 解析方法见下方「curl 备选：豆瓣即将上映页面解析方法」

### 第二步：票房/排片数据（可跳过）
- ~~`browser_navigate` → `maoyan.com/`~~ 猫眼**不可靠**，browser 也会触发验证码
- 若需要票房数据：直接标注"票房数据暂缺"，不强行抓取

### 第三步：OMDb API 批量获取评分（主要评分来源，2026-04-23 验证）

OMDb API 是目前获取 IMDb + RT 评分最可靠的方式（curl 直接调，国内可访问）。

**推荐流程（中文片名 → IMDb ID → OMDb 评分）：**
1. 用 IMDb 建议 API 获取 IMDb ID：
   ```bash
   curl -s "https://v2.sg.media-imdb.com/suggestion/x/{中文名_URL编码}.json"
   ```
2. 用 OMDb API 查询评分：
   ```bash
   curl -s "http://www.omdbapi.com/?i={IMDbID}&apikey=4a3b711b"
   # 返回: { "imdbRating": "8.4", "Ratings": [{"Source":"Rotten Tomatoes","Value":"94%"},...] }
   ```

**已知 OMDb 覆盖情况（实测 2026-04-23）：**
| 电影 | 豆瓣 | OMDb IMDb | OMDb RT | 状态 |
|------|------|-----------|---------|------|
| 挽救计划 | 8.6 | 8.4 | 94% | ✅ |
| 情感价值 | 7.6 | 7.7 | 95% | ✅ |
| 我，许可 | 8.3 | 8.3 | - | ✅ |
| 密探 | 7.8 | 7.2 | - | ✅ |
| 呼啸山庄 | - | 6.2 | 58% | ✅ |
| 超级马力欧银河大电影 | 7.0 | 6.4 | - | ✅ |
| 器子 | - | N/A | N/A | ⚠️ 收录无评分 |
| 我的妈耶 | - | N/A | N/A | ⚠️ 收录无评分 |
| 天才游戏 | - | - | - | ❌ 未收录 |

**降级方案**：OMDb 查不到的再用 RT browser 搜索英文名（英文片名 RT 命中率更高）。

### 第四步：烂番茄（RT browser 补充）

**必须用 browser + 英文名**（OMDb 查不到的情况下）：
1. IMDb 建议 API 获取英文名
2. `browser_navigate` → `rottentomatoes.com/search/?search={英文名}`
3. 从 snapshot 中找分数：`Certified fresh score. 94%` 或 `Rotten score. 43%`
4. **关键：RT 不支持中文搜索，必须先找到英文名**

### 第五步：时光网数据（已不可用）
- ~~`film.mtime.com/`~~ Mtime 搜索接口 curl 返回数据格式异常，解析失败
- 时光网评分**跳过**，在报告中标注"时光网数据暂缺"

### 第六步：香港电影（暂缓）
- ~~`browser_navigate` → `hkmovie6.com/`~~ 之前 browser 访问超时
- 香港电影**暂缓**，或尝试直接用已知 URL

---

## 输出格式

### 每日推送路径
`{obsidian_path}/{YYYY-MM-DD}-电影日报.md`

### 每周推送路径
`{obsidian_path}/每周电影推荐-YYYY-Www.md`（覆盖写入）

### 报告结构

```markdown
# 电影日报 | {YYYY-MM-DD}

> 大陆热映 N 部 | 即将上映（30日内）M 部 | 香港澳门 K 部（暂缓）

---

## 🎬 本周必看 ⭐⭐⭐⭐（综合分 ≥ 7.5）

### [电影名]（发行地区）
- 发行地区：大陆 / 香港 / 美国 / 多地区
- 类型：[类型标签]
- 导演：xxx
- 主演：xxx / xxx / ...
- 上映日期：YYYY-MM-DD（热映中）
- 豆瓣评分：⭐ X.X（N万人评价）
- IMDb：⭐ X.X（如有）
- 烂番茄：🍅 XX%（影评人）（如有）
- 综合推荐：⭐⭐⭐⭐（X.XX/10）
- 票价：待查（票价数据暂缺时可写"待查"）
- 购票：猫眼 / 淘票票
- 简介：（1-2句话）
- 推荐理由：（适合xxx人群，为什么值得看）

---

## 🔥 口碑黑马（豆瓣 ≥ 7.0 但综合分较低，或国际高分但豆瓣一般的佳作）

### [电影名]
- 豆瓣评分：⭐ X.X
- 综合推荐：⭐⭐⭐（X.XX/10）
- 简评：（口碑与市场表现的反差分析）

---

## ⚠️ 谨慎选择（豆瓣 6.5-7.0 或 RT < 50%）

### [电影名]
- 豆瓣评分：⭐ X.X | IMDb：⭐ X.X | RT：🍅 XX%
- 综合推荐：⭐⭐（X.XX/10）
- 简评：（口碑问题说明）

---

## 🎭 类型推荐

### [类型名]
**[电影名]** — 豆瓣X.X，简介

---

## 📅 即将上映（30日内·重点关注）

### 本周上映（MM月DD日-MM月DD日）
| 电影 | 上映日 | 类型 | 发行 | 想看人数 |
|------|--------|------|------|---------|
| ... | ... | ... | ... | ... |

### 重点推荐：XXXX（MM月DD日）
- 想看人数：XX万
- 简评

---

## 👫 场景推荐

### 情侣
**电影名** — 原因

### 独自观影
**电影名** — 原因

### 合家欢
**电影名** — 原因

---

## ❌ 建议跳过（豆瓣 < 6.5）

| 电影 | 豆瓣 | 问题 |
|------|------|------|
| ... | ... | ... |

---

## ℹ️ 数据说明

- 豆瓣评分：✅ 已获取（curl 直连广州热映页）
- IMDb评分：⚠️ 部分获取（OMDb API，国产新片命中率约 40-60%）
- 烂番茄：⚠️ 部分获取（RT browser 搜索英文名）
- 时光网：❌ 暂不可用（接口异常）
- 香港/澳门电影：⏸️ 暂缓（browser 访问超时）
- 票房/排片数据：❌ 暂缺（猫眼触发验证码）

---

*由 电影情报员 自动生成 | {YYYY-MM-DD HH:MM}*
```

---

## 类型标签映射

从豆瓣类型字段提取，标准化为：
- 剧情 / 喜剧 / 动作 / 爱情 / 科幻 / 悬疑 / 惊悚 / 恐怖 / 动画 / 纪录片 / 战争 / 奇幻 / 冒险 / 音乐 / 犯罪 / 家庭 / 历史 / 传记 / 短片

## 场景标签规则

- **情侣**：爱情/浪漫喜剧
- **独自观影**：悬疑/烧脑/文艺/剧情
- **合家欢**：动画/喜剧/家庭/冒险

---

## 已知当前热映电影（2026-05-03 豆瓣+OMDb 验证）

| 电影 | 豆瓣分 | OMDb IMDb | OMDb RT | 类型 | 发行 | 备注 |
|------|--------|-----------|---------|------|------|------|
| 挽救计划 | 8.6 | 8.4 | 94% | 喜剧/科幻 | 美国 | ✅ 三平台高分 |
| 我，许可 | 8.3 | N/A | N/A | 剧情/家庭 | 中国大陆 | ⚠️ OMDb无收录 |
| 寂静的朋友 | 7.9 | N/A | 100% | 剧情/科幻 | 德国/匈牙利/法国 | ✅ RT 100%满分 |
| 消失的人 | 7.7 | N/A | N/A | 剧情/悬疑/犯罪 | 中国大陆 | ⚠️ IMDb匹配失败 |
| 情感价值 | 7.6 | 7.7 | 95% | 剧情/喜剧 | 挪威/德国/丹麦 | ✅ |
| 迈克尔·杰克逊：巨星之路 | 7.5 | 7.7 | **38%** | 剧情/传记/音乐 | 美国 | ⚠️ RT 38%极低！ |
| 飞驰人生3 | 7.3 | N/A | N/A | 喜剧/运动 | 中国大陆 | ⚠️ OMDb无收录 |
| 寒战1994 | 7.2 | N/A | N/A | 剧情/动作/犯罪 | 中国香港/大陆 | ⚠️ IMDb匹配失败 |
| 寒战2 | 7.2 | 6.5 | 60% | 动作/犯罪 | 中国香港/大陆 | ⚠️ IMDb/RT 均低于豆瓣 |
| 超级马力欧银河大电影 | 7.0 | 6.4 | N/A | 动画/冒险 | 日本/美国 | ⚠️ IMDb 仅6.4 |
| 10间敢死队 | 6.8 | N/A | N/A | 动作/喜剧 | 中国大陆 | 谨慎选择 |
| 燃比娃 | 6.7 | N/A | N/A | 动画/奇幻 | 中国大陆 | 谨慎选择 |
| 穿普拉达的女王2 | 6.6 | N/A | N/A | 剧情/喜剧 | 美国 | 谨慎选择 |

**⚠️ 特别注意：RT 评分可能与豆瓣/IMDb 严重分歧**
- "Michael"（迈克尔·杰克逊：巨星之路）：豆瓣7.5 + IMDb7.7，但 RT 仅38%——口碑两极化，购票前建议先看影评
- "寒战2"：豆瓣7.2，RT 60%，IMDb 6.5——续集质量下滑

## 即将上映（30日内·2026-05-03 更新）

| 电影 | 上映日 | 类型 | 发行 | 想看人数 | 备注 |
|------|--------|------|------|---------|------|
| 浴血困牛山 | 05月04日 | 剧情/战争 | 中国大陆 | 149 | 本周上映 |
| 真人快打2 | 05月08日 | 动作/科幻/奇幻 | 美国 | 5,239 | |
| 青铜葵花 | 05月08日 | 剧情 | 中国大陆 | 2,512 | |
| 再见，朱莉娅 | 05月13日 | 剧情 | 苏丹 | 1.3万 | |
| 大白鲨 | 05月15日 | 剧情/惊悚/冒险 | 美国 | 3.3万 | 经典重映 |
| 出入平安 | 05月16日 | 剧情/灾难/家庭 | 中国大陆 | 1.1万 | |
| 绵羊侦探团 | 05月16日 | 喜剧/动作/悬疑 | 爱尔兰 | 1.0万 | |
| 一个男人和一个女人 | 05月16日 | 剧情 | 中国大陆 | 7,276 | |
| 星球大战：曼达洛人与古古 | 05月22日 | 动作/科幻/奇幻 | 美国 | 1.1万 | |
| 今晚正好 | 05月22日 | 剧情/喜剧/爱情 | 中国大陆 | 2,661 | |
| 森中有林 | 05月23日 | 剧情/爱情/犯罪 | 中国大陆 | 8,191 | |
| 记忆碎片 | 05月29日 | 犯罪/剧情/悬疑 | 美国 | **39.2万** | ⭐ 本周最热 |
| 爱是愤怒 | 06月19日 | 爱情/犯罪 | 中国大陆 | 3,047 | |
| 绝密任务 | 06月19日 | 动作/战争/犯罪 | 中国大陆 | 1,667 | |
| 玩具总动员5 | N/A | 剧情/喜剧/动画 | 美国 | 2.7万 | |
| 超级少女 | N/A | 动作/科幻/奇幻 | 美国 | 7,091 | |

**重点关注：记忆碎片**（5月29日）——想看人数39万，本周进口片最受期待

---

## ⚠️ 通用数据核验铁律（适用于所有内容类型）

**场景**：用户要求提供某艺人的"热门歌曲/影视/作品"排行，或要求列出带播放量/热度排名/榜单等具体数字的列表时，**禁止直接使用记忆或常识数据**。

**正确流程**：
1. 找到该平台的官方 API 或可解析页面
2. 实际请求并获取数据
3. 整理并呈现

**已验证可用的 API 端点**：

| 平台 | 端点 | 说明 |
|------|------|------|
| 网易云音乐 | `https://music.163.com/api/artist/{artistID}` | 返回歌手热门歌曲50首，按平台热度排序，含 `popularity` 字段。例：`artist/5781` = 薛之谦 |
| 网易云音乐 | `https://music.163.com/api/search/get?s={keyword}&type=1` | 搜索歌曲，返回 `popularity` 字段 |
| 网易云音乐 | `https://music.163.com/api/toplist/detail?id={榜单ID}` | 榜单详情，`id=3778678`=热歌榜，返回曲目列表 |

**踩过的坑**：
- ❌ 歌手热门歌曲排名不能靠记忆或常识猜——同一艺人在不同平台的排名差异很大（如《丑八怪》仅排名20+，《天外来物》才是网易云Top3）
- ❌ 播放量数字（如"30亿+"）不能随口编，必须在平台有公开数据时才写
- ✅ 实在找不到具体播放量时，写"网易云热度 #N"即可，不要捏造数字

**验证方法**：实际发出 HTTP 请求，解析响应，不要在脑子里"我觉得"。

---

## 依赖工具

- `browser_navigate` + `browser_snapshot`（主要抓取方式）
- `write_file`（写入 Obsidian）
- `open -a Typora`（打开报告）

## 参考资料

- `references/netease-music-api.md` — 网易云音乐 API 端点（歌手热度、榜单详情），本次发现
