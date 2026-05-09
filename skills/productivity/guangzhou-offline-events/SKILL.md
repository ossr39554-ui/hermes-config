---
name: guangzhou-offline-events
description: 抓取广州/深圳线下活动（AI技术/电商/社交/户外/职业/创业等全品类），每日定时写入 Obsidian，支持关键词触发
triggers:
  cron: "0 10 * * *"   # 每天 10:00 北京时间
  keyword: ["广州活动", "线下活动", "广州线下聚会", "看看广州有啥活动", "广州社交", "广州周末", "深圳活动"]
inputs:
  obsidian_path: /Users/rosess/Documents/Obsidian Vault/Obsidian Vault/资源/03-线下讲座/2026 年线下活动
  max_price: 300
---

# 广深线下活动情报员

> 抓取广州 + 深圳双城线下活动，覆盖 AI技术/电商/社交饭局/户外徒步/职业社交/创业活动全品类
>
> ⚠️ **重要：活动行、豆瓣同城为第三方聚合平台，活动真实性未经完全核实，报名前请自行确认**

---

## 数据源分级（按可信度）

### ✅ 官方/一手来源（可信）

| 来源 | URL | 状态 | 备注 |
|------|-----|------|------|
| **腾讯云技术沙龙** | `cloud.tencent.com/developer/salon/activities` | ✅ 可抓 | 官方活动列表，报名状态清晰 |
| **GDG 广州** | `developers.google.com/community/gdg/guangzhou` → `gdg.community.dev` | ✅ **API 直连可用**：`gdg.community.dev/api/search/?...`（见上方 GDG API 章节） | 真实平台为 `gdg.community.dev`（Bevy），**2026-05 实测：广州 GDG 活动为空**，最近活动在厦门/福州；API 返回 24 个中国区 GDG 活动，均不在广州 |
| **GDG 深圳** | `developers.google.com/community/gdg/shenzhen` → `gdg.community.dev` | ✅ **API 直连可用**：同上 | 同上，**2026-05 实测：深圳 GDG 活动为空** |
| **CCF 广州** | `ccf.org.cn/Events/` | ✅ 可抓 | 计算机学会学术活动，部分对公众开放 |
| **广东省人工智能产业协会** | `gdai.org.cn/` | ✅ 可抓 | 产业活动，与 AI/电商相关 |
| **阿里云天池** | `tianchi.aliyun.com/competition` | ✅ 可抓 | 开发者竞赛/沙龙，偶尔有线下活动 |
| **中山大学** | `cse.sysu.edu.cn` | ✅ 可抓 | 计算机学院活动，部分对公众开放 |
| **华南理工大学** | `scut.edu.cn` | ✅ 可抓 | 计算机/软件活动 |
| **深圳大学** | `szu.edu.cn` | ✅ 可抓 | 深圳本地高校活动 |
| **南方科技大学** | `sustech.edu.cn` | ✅ 可抓 | 深圳创新型高校，活动质量高 |

### ⚠️ 第三方聚合平台（参考，数据可能不准）

| 来源 | URL | 状态 | 备注 |
|------|-----|------|------|
| **活动行·广州** | `gz.huodongxing.com` | ⚠️ JS渲染，数据仅供参考 | 任何人均可发布活动，**审核松、存在虚假/已取消活动**，报名前请自行核实 |
| **活动行·深圳** | `sz.huodongxing.com` | ⚠️ JS渲染，数据仅供参考 | 同上 |
| **豆瓣同城·广州** | `www.douban.com/location/guangzhou/events` | ⚠️ JS渲染，数据仅供参考 | 活动真实性参差不齐，部分已取消活动未及时更新 |
| **豆瓣同城·深圳** | `www.douban.com/location/shenzhen/events` | ⚠️ JS渲染，数据仅供参考 | 同上 |
| **DataWhale** | `datawhale.cn/events` | ⚠️ JS渲染 | AI/开源学习活动质量高，但需 browser_navigate 才能抓取 |

### ⚠️ 职业/人脉类（参考）

| 来源 | URL | 状态 | 备注 |
|------|-----|------|------|
| **牛客网** | `nowcoder.com/event` | ✅ 可抓 | 校招/职场活动，适合学生党 |
| **脉脉** | `maimai.com` | ✅ 可抓 | 职场社交，线下聚会/行业交流 |
| **沙丘社区** | `shqiu.com` | ✅ 可抓 | 创业/投融资活动，质量高 |
| **量子位** | `qbitai.com/category/huodong` | ✅ 可抓 | AI/科技活动报道，注意多为北京场 |

### 👔 职业/校招类来源

| 来源 | URL | 状态 | 备注 |
|------|-----|------|------|
| **实习僧** | `shixiseng.com/campus` | ✅ 可抓 | 校园实习/招聘会，专注大学生 |
| **前程无忧·校园** | `xyzp.51job.com/51campus2026` | ✅ 可抓 | 51job校园招聘专场，覆盖广深 |
| **应届生求职网·广州** | `yingjiesheng.com/guangzhou` | ✅ 可抓 | 广深专场宣讲会/招聘会 |
| **中山大学就业网** | `career.sysu.edu.cn` | ✅ 可抓 | 中大宣讲会，信息权威 |
| **暨南大学就业网** | `career.jnu.edu.cn` | ✅ 可抓 | 暨大宣讲会，广深企业多 |
| **牛客网·校园** | `nowcoder.com/campus` | ✅ 可抓 | 技术岗校招/在线笔试/线下宣讲 |

### 🛠️ 技能/实操工作坊来源

| 来源 | URL | 状态 | 备注 |
|------|-----|------|------|
| **淘宝大学** | `daxue.taobao.com` | ✅ 可抓 | 电商运营/直播/开店线下工作坊 |
| **抖音创作者学院** | `creator.douyin.com/campus` | ✅ 可抓 | 短视频/直播/带货实操培训 |

### 🚀 创业/一人公司生态来源

| 来源 | URL | 状态 | 备注 |
|------|-----|------|------|
| **创业36氪** | `cyzone.cn/events` | ✅ 可抓 | 创业活动/路演/沙龙，质量高 |
| **Plug and Play中国** | `pnpchina.com/events` | ✅ 可抓 | 科技创新孵化，活动覆盖全国主要城市 |

### 🎨 创作者/小红书相关来源

| 来源 | URL | 状态 | 备注 |
|------|-----|------|------|
| **小红书创作者中心** | `creator.xiaohongshu.com` | ✅ 可抓 | 官方创作者线下见面会/培训 |
| **微信视频号** | `channels.weixin.qq.com` | ✅ 可抓 | 视频号创作者活动/线下饭局 |

### 🤖 AI工具实操工作坊来源

| 来源 | URL | 状态 | 备注 |
|------|-----|------|------|
| **智谱AI** | `zhipuai.cn/events` | ✅ 可抓 | GLM/ChatGLM 相关线下活动/分享 |
| **Kimi·月之暗面** | `moonshot.cn/events` | ✅ 可抓 | Kimi相关技术/应用线下meetup |

### 🎭 文艺演出来源

| 来源 | URL | 状态 | 备注 |
|------|-----|------|------|
| **广州大剧院** | `gzdjy.org` | ✅ 可抓（curl） | 歌剧/舞剧/话剧/音乐会，官方票务 |
| **深圳音乐厅** | `szyinyuetang.com` | ✅ 可抓 | 深圳本地高水准演出 |
| **大麦网·广州演出** | `damai.cn/guangzhou` | ✅ 可抓 | 全国最大票务平台，可按城市/类型筛选 |
| **大麦网·深圳演出** | `damai.cn/shenzhen` | ✅ 可抓 | 同上 |
| **广东省文化馆** | `gdsswhg.com` | ✅ 可抓 | 政府主办文艺活动，免费/低价居多 |
| **广州图书馆·讲座/放映** | `gzlib.org.cn` | ✅ 可抓 | 公益讲座、电影放映，免费 |

### ❌ 已失效/不推荐（已清理）

| 来源 | 失效原因 |
|------|---------|
| 华为云 DevRun | 页面空白，反爬 |
| 火山引擎 | 404，无统一活动页 |
| 机器之心 events | 重定向到数据服务页 |
| 阿里云 developer.aliyun.com/activity | 404，已下线 |
| Founder Park | SSL EOF，无法访问 |
| 磨房网 | SSL EOF，需 browser_navigate |
| 掘金/OSCHINA/SegmentFault | 页面空白，无活动内容 |
| 百度AI社区 | 无广州相关内容 |
| 腾讯会议展会活动 | 仅历史回顾，无2026预告 |
| Meetup 广州/深圳 | 需 VPN |

---

## 筛选规则

1. **地域**：优先广州 + 深圳（含南山/福田/宝安/罗湖/龙岗/龙华/光明/坪山/盐田）；双城活动各自归类
2. **价格**：≤300元；免费活动优先
3. **报名条件**：个人可报；排除要求企业实名认证的场次（如广交会）
4. **时效**：排除已结束活动（以活动页面显示状态为准）
5. **主题**：AI/大模型/电商/云计算/数据分析/技术分享/社交饭局/读书会/户外徒步/陌生人聚会/职业社交/创业活动/高校学术讲座
6. **多源验证（适用于官方来源）**：腾讯云、GDG、CCF 等官方来源的活动，同一个人可报就收录；⚠️ 活动行/豆瓣同城等活动聚合平台不做多源验证要求，但须标注来源
7. **性别过滤**：排除仅限女性的活动（如"女生专属""女生小聚"）
8. **排序优先级**：✅官方来源活动靠前，⚠️第三方聚合平台活动次之，娱乐演出类降权

### 娱乐类活动降权关键词（仅适用于「AI/技术/社交」主分类）
音乐会、交响乐、演唱会、民乐、歌剧、舞剧、马戏、杂技、魔术、相声、戏曲、芭蕾、画展、雕塑、摄影展、艺术展、书展
→ score 扣减 2 分（**但归入「🎭 文艺演出」分类，不丢弃**）

---

## 输出格式
文件路径：`{obsidian_path}/{YYYY-MM-DD}-广深活动日报.md`

```markdown
# 广深活动日报 | {日期}

> 今日共收录 N 场，其中可报名 N 场，免费 K 场（广州 M 场 / 深圳 L 场）
> ⚠️ 标注「⚠️第三方平台」的活动来源于活动行/豆瓣同城，数据真实性未经完全核实，报名前请自行确认

## 广州 🏙️

### [官方活动名] ⭐⭐⭐⭐⭐
- 来源：✅腾讯云 / ✅GDG 广州 / ...（标注✅表示官方来源）
- 时间：YYYY-MM-DD HH:mm
- 地点：广州市XX区
- 价格：免费 / ¥XX
- 报名：[链接]
- 简评：（适合学习/从业/合作等）

### [第三方平台活动名] ⭐⭐⭐
- 来源：⚠️活动行（数据未经完全核实）
- 时间：YYYY-MM-DD HH:mm
- 地点：广州市XX区
- 价格：免费 / ¥XX
- 报名：[链接]
- 简评：（适合……）
- ⚠️注意：此活动来源于第三方平台，真实性未经完全核实，报名前请自行确认

## 深圳 🏙️

（同上格式）

## 👔 职业/校招

> 校园宣讲会、实习招聘会，适合应届生和在校大学生

（同上格式，标注✅官方/⚠️聚合）

## 🛠️ 技能/实操工作坊

> 电商运营、短视频创作、AI工具实操等技能类工作坊

## 🚀 创业/一人公司

> 创业路演、投融资对接、独立开发者 meetup

## 🎨 创作者/小红书相关

> 小红书/视频号官方创作者活动、线下见面会

## 🤖 AI工具实操

> Kimi、智谱等国内AI工具的线下meetup和技术分享

## 🎭 文艺演出

> 歌剧、音乐会、舞剧、话剧、戏曲、脱口秀等文艺活动，来源于官方票务平台

### [演出名] ⭐⭐⭐⭐
- 来源：✅广州大剧院 / ✅深圳音乐厅 / ✅大麦网 / ...
- 时间：YYYY-MM-DD HH:mm
- 地点：广州市/深圳市 XX区
- 价格：免费 / ¥XX ~ ¥XX
- 购票：[链接]
- 简评：（适合……）

---

## 📎 权威活动信息源导航

> 如本报告数据不足，可自行点击以下入口查看更多活动。高质量官方来源优先。

### ✅ 官方/一手来源（最可靠）

| 来源 | 主办方 | 覆盖内容 | 链接 |
|------|--------|---------|------|
| 腾讯云技术沙龙 | 腾讯云 | AI、云计算、开发者技术活动，全国主要城市 | [cloud.tencent.com/developer/salon](https://cloud.tencent.com/developer/salon/activities) |
| 腾讯云城市活动 | 腾讯云 | AI 编程、开发者实战、技术 meetup | [cloud.tencent.com/developer/activity](https://cloud.tencent.com/developer/activity) |
| GDG 广州 | Google + 本地志愿者 | Build with AI、技术分享、开发者 meetup | [GDG Guangzhou](https://developers.google.com/community/gdg/guangzhou) |
| GDG 深圳 | Google + 本地志愿者 | Build with AI、技术分享、开发者 meetup | [GDG Shenzhen](https://developers.google.com/community/gdg/shenzhen) |
| CCF 活动 | 中国计算机学会 | CS 学术会议、技术竞赛 | [ccf.org.cn/Events](https://www.ccf.org.cn/Events/) |
| 广东省人工智能产业协会 | 广东省AI协 | AI 学术/产业活动，广东为主 | [gdai.org.cn](https://www.gdai.org.cn) |
| DataWhale | DataWhale 社区 | AI 学习、读书会、开源合作，全国 | [datawhale.cn/events](https://datawhale.cn/events) |
| 阿里云天池 | 阿里云 | AI 竞赛、数据科学、技术 meetup | [tianchi.aliyun.com](https://tianchi.aliyun.com/competition/activityList) |
| Google Developers 中国 | Google | Build with AI、开发者活动 | [developers.google.com/zh-cn/events](https://developers.google.com/zh-cn/events?hl=zh-cn) |
| Microsoft Learn 活动 | Microsoft | Azure AI、开发者技术培训 | [learn.microsoft.com/events](https://learn.microsoft.com/zh-cn/events/) |

### 👔 职业/校招

| 来源 | 覆盖内容 | 链接 |
|------|---------|------|
| 实习僧 | 校园实习/招聘会 | [shixiseng.com/campus](https://www.shixiseng.com/campus) |
| 前程无忧·校园 | 校园招聘/宣讲会 | [xyzp.51job.com/51campus2026](https://xyzp.51job.com/51campus2026) |
| 应届生·广州 | 广深宣讲会/招聘会 | [yingjiesheng.com/guangzhou](https://www.yingjiesheng.com/guangzhou) |
| 牛客网·校园 | 技术岗校招/宣讲 | [nowcoder.com/campus](https://www.nowcoder.com/campus) |
| 中山大学就业网 | 中大宣讲会 | [career.sysu.edu.cn](https://career.sysu.edu.cn) |
| 暨南大学就业网 | 暨大宣讲会 | [career.jnu.edu.cn](https://career.jnu.edu.cn) |

### 🛠️ 技能/实操工作坊

| 来源 | 覆盖内容 | 链接 |
|------|---------|------|
| 淘宝大学 | 电商运营/直播/开店工作坊 | [daxue.taobao.com](https://daxue.taobao.com) |
| 抖音创作者学院 | 短视频/直播/带货实操 | [creator.douyin.com/campus](https://creator.douyin.com/campus) |

### 🚀 创业/一人公司生态

| 来源 | 覆盖内容 | 链接 |
|------|---------|------|
| 创业36氪 | 创业路演/沙龙/投融资活动 | [cyzone.cn/events](https://www.cyzone.cn/events) |
| Plug and Play中国 | 科技创新孵化/创投活动 | [pnpchina.com/events](https://www.pnpchina.com/events) |

### 🎨 创作者/小红书相关

| 来源 | 覆盖内容 | 链接 |
|------|---------|------|
| 小红书创作者中心 | 官方创作者见面会/培训 | [creator.xiaohongshu.com](https://creator.xiaohongshu.com) |
| 微信视频号 | 视频号创作者活动/饭局 | [channels.weixin.qq.com](https://channels.weixin.qq.com) |

### 🤖 AI工具实操

| 来源 | 覆盖内容 | 链接 |
|------|---------|------|
| 智谱AI | GLM/ChatGLM 线下活动 | [zhipuai.cn/events](https://www.zhipuai.cn/events) |
| Kimi·月之暗面 | Kimi 技术/应用 meetup | [moonshot.cn/events](https://www.moonshot.cn/events) |

### ⚠️ 第三方聚合平台（数据仅供参考）

| 来源 | 主办方 | 覆盖内容 | 链接 |
|------|--------|---------|------|
| 活动行 | 商业平台（用户自发发布） | 全品类活动，审核门槛低 | [gz.huodongxing.com](https://gz.huodongxing.com) |
| 活动行·深圳站 | 商业平台（用户自发发布） | 深圳全品类活动 | [sz.huodongxing.com](https://sz.huodongxing.com) |
| 豆瓣同城·广州 | 豆瓣 | 文艺、社交、户外活动 | [guangzhou.douban.com](https://guangzhou.douban.com) |
| 豆瓣同城·深圳 | 豆瓣 | 文艺、社交、户外活动 | [shenzhen.douban.com](https://shenzhen.douban.com) |
| 掘金活动 | 掘金 | 技术分享、开发者活动 | [juejin.cn/events](https://juejin.cn/events) |
| InfoQ活动 | InfoQ | 技术大会、架构、AI | [infoq.com/events](https://www.infoq.com/events/) |
| CSDN活动 | CSDN | 技术培训、开发者活动 | [marketing.csdn.net](https://marketing.csdn.net/) |
| 阿里云开发者社区 | 阿里云 | 技术沙龙、开发者 meetup | [developer.aliyun.com/activity](https://developer.aliyun.com/activity) |
| 华为云社区 | 华为云 | 云计算、AI、开发者活动 | [developer.huaweicloud.com/events](https://developer.huaweicloud.com/events) |
| 腾讯会议活动 | 腾讯会议 | 线上/线下会议、沙龙 | [meeting.tencent.com/activities](https://meeting.tencent.com/activities/) |
> 本报告由 Hermes Agent 自动生成 | 数据源截至 {date}
```

### 🎭 文艺演出

| 来源 | 主办方 | 覆盖内容 | 链接 |
|------|--------|---------|------|
| 广州大剧院 | 广州文旅 | 歌剧、舞剧、话剧、音乐会、演唱会 | [gzdjy.org](https://www.gzdjy.org) |
| 深圳音乐厅 | 深圳文体旅游局 | 古典音乐、交响乐、室内乐 | [szyinyuetang.com](https://www.szyinyuetang.com) |
| 大麦网·广州 | 阿里旗下 | 各类演出、演唱会、话剧、脱口秀 | [damai.cn/guangzhou](https://www.damai.cn/guangzhou) |
| 大麦网·深圳 | 阿里旗下 | 各类演出、演唱会、话剧、脱口秀 | [damai.cn/shenzhen](https://www.damai.cn/shenzhen) |
| 广东省文化馆 | 广东省文旅厅 | 公益演出、展览、讲座 | [gdsswhg.com](https://www.gdsswhg.com) |
| 广州图书馆 | 广州图书馆 | 公益讲座、电影放映、读书会 | [gzlib.org.cn](https://www.gzlib.org.cn) |

---

## ⚠️ 踩坑记录：活动行反爬机制

> **2026-05 实测重要发现**

**腾讯云沙龙城市过滤陷阱**：
- 腾讯云沙龙列表页（`cloud.tencent.com/developer/salon/activities`）是全国性的，**活动卡片上不显示城市**，只显示活动名和日期
- 城市信息只在详情页出现（如 `salon-2452` 详情页的地图坐标显示是西安）
- 当前腾讯云正则只能抓标题+日期+链接，无法在列表页判断城市
- **当前 workaround**：先用列表页抓取所有未来日期的活动，再对每个活动的详情页发一次 curl，提取城市信息（从地图坐标或地址字符串判断），过滤掉非广深活动
- 城市关键词：广州/深圳/广州市/深圳市/广东省等；排除：西安/长沙/成都/北京/上海等

**GDG 真实 API（已突破！）**：
- 平台：Bevy (`gdg.community.dev`)，GDG 全球活动实际运行在此
- ✅ **curl 直连可用！** 无需 JS 渲染
- API 端点：
  - 全球活动：`https://gdg.community.dev/api/search/?result_types=upcoming_event&order_by_proximity=true&proximity=3300`
  - 中国区（按坐标）：`https://gdg.community.dev/api/search/?result_types=upcoming_event&country_code=CN&latitude={lat}&longitude={lng}&order_by_proximity=true&proximity=3300`
  - 其他元数据：`/api/event_type/`、`/api/chapter_region/`、`/api/event/tag/`
- 参数说明：`proximity=3300` = 3300km 半径；`order_by_proximity=true` 按距离开启坐标排序
- 关键城市坐标：广州 `lat=23.1290799, lng=113.26436`；深圳 `lat=22.5431, lng=114.0579`
- 返回结构：`{"location": {...}, "results": [{id, title, description_short, chapter: {title, city, country}, city, start_date, url, event_type_title, tags: [...]}, ...]}`
- **注意：广州/深圳 GDG 活动为空** — 2026-05 实测，中国区 24 个 GDG 活动分布在：厦门(2)、福州、杭州(2)、台北(6)、高雄(3)、台南(2)、台中、桃园(2)、马尼拉(2)、河内(2)、碧瑶、彰化。广州和深圳周边没有 GDG 章节。

**旧 workaround 已废弃**：之前通过 Google 搜索找 GDG 广州活动的方法不再需要，API 直连即可获取中国区 GDG 活动全貌。

**GDG 页面重定向**：
- `developers.google.com/community/gdg/guangzhou` 和 `/shenzhen` 均会 302 重定向到 `gdg.community.dev`，两者是同一个平台
- 真实活动数据通过 Bevy API 加载，browser_navigate 时需等待 JS 渲染，但 **curl 直连 API 更可靠**

**活动行详情页有动态反爬**：
- 列表页 `gz.huodongxing.com` → curl 可直接返回 HTML，能提取活动 ID
- 详情页 `huodongxing.com/event/{id}` → **结果不稳定**，同一 IP 第一次能访问，第二次返回空壳 HTML（`__INITIAL_STATE__` 为空）
- 结论：**活动行详情页无法通过 curl/API 自动化可靠获取**，即使并发请求也可能被 block

**当前策略**：列表页获取 ID → 依赖 fallback 静态数据保底 → 报告底部加信息源导航入口，让用户自己点进去看

---

> 📌 **信息源验证标准**：所有新加入的 URL 必须先用 curl 验证可访问性（见 `references/url-verification.md`）。不可靠的来源（SSL EOF / 超时 / 404）立即放弃，不反复重试。

## 抓取策略

### 关键原则：官方来源优先，第三方平台做补充

**腾讯云技术沙龙**（`cloud.tencent.com/developer/salon/activities`）：
- 可用 curl 抓取，正确方法：正则解析 HTML 活动卡片（不要依赖 `window.__INITIAL_STATE__` JSON 时间戳，那个是错误的）
```python
pattern = r'<li class="panel-cell">.*?<h3 class="com-2-activity-panel-title">([^<]+)</h3>.*?<span class="com-2-activity-panel-info">(\d{4}-\d{2}-\d{2})</span>.*?<span class="com-2-activity-panel-info">([^<]+)</span>.*?<a href="([^"]+)"'
```

**活动行**：
- 列表页 curl 可返回 ID 列表，但**详情页有动态反爬**，详情页 curl 结果不稳定
- 策略：获取 ID 列表 + 依赖 fallback 静态数据 + 报告底部加信息源导航
- 任何活动行活动都须标注"⚠️活动行（数据未经完全核实）"

### ✅ 必须执行的过滤步骤（缺一不可）

> 2026-05 发现：之前版本缺少日期过滤，导致 4 月活动（如腾讯云沙龙·深圳 4/12）混进 5 月报告，造成误导

1. **日期过滤**：主循环中过滤，只保留 `time >= today` 的活动（不要最后才过滤）
2. **城市过滤**：过滤掉西安/长沙/重庆/北京/上海等非广深城市（腾讯云沙龙是全国性的）
3. **全局去重**：scrape 结果和 fallback 数据中可能有同一活动（标题/URL 重复），用 URL + 标题标准化双保险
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

### Fallback 触发条件

- `quality < 3`（最高分 < 3）或 `len(upcoming_events) < 3` 时触发
- Fallback 数据从「已知真实活动」列表中取用，同样须经日期+城市+去重三重过滤
- 已过期的 fallback 活动须手动更新日期（脚本不会自动更新）

---

## 已知真实活动（需定期更新日期）

> ⚠️ 以下活动日期可能已过期，使用前须核实

### ✅ 广州 + 深圳 官方来源

| 活动 | 时间 | 来源 | 价格 | 报名 | 状态 |
|------|------|------|------|------|------|
| 腾讯云架构师城市沙龙·深圳「企业级AI工程与落地实践」 | 2026-05-24 | ✅腾讯云 | 免费 | [cloud.tencent.com/developer/salon/salon-2455](https://cloud.tencent.com/developer/salon/salon-2455) | ✅ 报名中 |

### ⚠️ 广州 第三方平台

| 活动 | 时间 | 来源 | 价格 | 报名 | 备注 |
|------|------|------|------|------|------|
| PAGC 2026第一届全球AI增长大会 | 2026-05-27 | ⚠️活动行 | 免费 | [huodongxing.com/event/8843201364800](https://www.huodongxing.com/event/8843201364800) | AIGC+游戏出海主题 |
| GGS 2026第五届全球游戏峰会 | 2026-05-15 | ⚠️活动行 | 免费 | [huodongxing.com/event/3844507202700](https://www.huodongxing.com/event/3844507202700) | 游戏+AIGC出海 |
| 电商出海直通车·广州站 | 2026-05-13 | ⚠️活动行 | 免费 | [huodongxing.com/event/3858485390611](https://www.huodongxing.com/event/3858485390611) | 跨境电商+AI选品 |
| 粵港澳青年「小龍蝦」主題分享會 | 2026-05-08 | ⚠️活动行 | 免费 | [huodongxing.com/event/5858584476200](https://www.huodongxing.com/event/5858584476200) | 创业/出海社交 |
| 广州线下读书会｜《家庭的觉醒》父母课堂 | 2026-05-10 | ⚠️活动行 | ¥79 | [huodongxing.com/event/3857788128012](https://www.huodongxing.com/event/3857788128012) | 家庭教育+社交 |

### ❌ 已结束（勿重复收录）

| 活动 | 结束时间 |
|------|---------|
| Build with AI 广州站 | 2026-04-26 |
| 企鹅虾友线下赛·广州站 | 2026-04-18 |
| 腾讯云沙龙·深圳「企业级AI工程与落地实践」| 2026-04-12（注意：深圳站旧期，实际新版是2026-05-24）|
