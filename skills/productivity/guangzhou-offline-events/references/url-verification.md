# 信息源验证参考手册

## URL 可访问性验证流程

任何计划加入 skill 的信息源，必须经过以下验证流程，**不可仅凭主观判断或搜索结果添加**：

```bash
# 第一步：检查 HTTP 状态码（10秒超时）
curl -s -o /dev/null -w "%{http_code} %{url_effective}\n" --max-time 10 "https://target-url.com"

# 第二步：跟踪重定向（follow redirect）
curl -s -L -o /dev/null -w "%{http_code} -> %{url_effective}\n" --max-time 10 "https://target-url.com"
```

**判断标准：**
- `200` → ✅ 可用，继续验证内容
- `301/302` → ✅ 可用（跟随重定向），记录最终 URL
- `000`（curl error 35/7）→ ❌ SSL EOF / 连接失败，**不可用**，放弃
- `404` → ❌ 页面不存在，尝试其他 URL 路径或放弃

## 已验证可用来源（2026-05 实测）

### 职业/校招类
| 来源 | URL | 结果 |
|------|-----|------|
| 实习僧 | shixiseng.com/campus | 200 ✅ |
| 前程无忧·校园 | xyzp.51job.com/51campus2026 | 200 ✅ |
| 应届生·广州 | yingjiesheng.com/guangzhou | 200 ✅ |
| 牛客网·校园 | nowcoder.com/campus | 200 ✅ |
| 暨南大学就业网 | career.jnu.edu.cn | 200 ✅ |
| 中山大学就业网 | career.sysu.edu.cn | 200 ✅ |

### 技能/实操工作坊类
| 来源 | URL | 结果 |
|------|-----|------|
| 淘宝大学 | daxue.taobao.com | 200 ✅ |
| 抖音创作者学院 | creator.douyin.com/campus | 200 ✅ |

### 创业/一人公司类
| 来源 | URL | 结果 |
|------|-----|------|
| 创业36氪 | cyzone.cn/events | 200 ✅ |
| Plug and Play中国 | pnpchina.com/events | 200 ✅ |

### 创作者/小红书类
| 来源 | URL | 结果 |
|------|-----|------|
| 小红书创作者中心 | creator.xiaohongshu.com | 200 ✅ |
| 微信视频号 | channels.weixin.qq.com | 200 ✅ |

### AI工具实操类
| 来源 | URL | 结果 |
|------|-----|------|
| 智谱AI | zhipuai.cn/events | 200 ✅ |
| Kimi moonshot | moonshot.cn/events | 200 ✅ |

### 文艺演出类
| 来源 | URL | 结果 |
|------|-----|------|
| 广州大剧院 | gzdjy.org | 200 ✅ |
| 深圳音乐厅 | szyinyuetang.com | 200 ✅ |
| 大麦网·广州 | damai.cn/guangzhou | 200 ✅ |
| 大麦网·深圳 | damai.cn/shenzhen | 200 ✅ |
| 广东省文化馆 | gdsswhg.com | 200 ✅ |
| 广州图书馆 | gzlib.org.cn | 200 ✅ |

## 已确认失效来源（勿重复尝试）

| 来源 | 失败原因 |
|------|---------|
| Founder Park (founderpark.com/.cn) | SSL EOF，curl 完全无法建立连接 |
| 线性资本 (linearvc.cn) | SSL EOF |
| 磨房网 | SSL EOF |
| 华南理工大学就业网 | 连接超时 |
| 广东省人社局 | 连接超时 |
| 3W Coffice | 连接超时 |
