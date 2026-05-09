# MiniMax API 速率限制 & 并发配置（2026-05 实测）

## 音乐生成（Music Generation）

| 账户类型 | RPM | CONN（最大并发任务） |
|---------|-----|---------------------|
| 免费用户 | 3 | 3 |
| **付费用户** | **120** | **20** |

> 实测：20 并发跑 57 首音乐，约 5 分钟全部完成，无任何 2011 错误。

**安全并发配置：**
```python
from concurrent.futures import ThreadPoolExecutor
MAX_CONCURRENT = 20  # 付费用户上限
```

## 图片生成（Image Generation）

| 账户类型 | RPM |
|---------|-----|
| 免费用户 | 未确认 |
| **付费用户** | **10** |

> 实测：5 并发 + 每请求间隔 7 秒，稳定不触发 1002 限流。

**安全并发配置：**
```python
import threading
sem = threading.Semaphore(5)  # 降并发保安全
time.sleep(7)                 # 请求间隔 7 秒（10 RPM 留余量）
```

## 响应字段 `data` 结构（易错）

图片 API 返回的 `data` 字段类型不固定，必须兼容：

```python
raw = result.get("data", {})
if isinstance(raw, list):           # 有时返回列表
    raw = raw[0] if raw else {}
if not isinstance(raw, dict):       # 有时字段缺失变成 None
    raw = {}

img_b64 = raw.get("image_base64", "")
if isinstance(img_b64, list):       # 甚至可能 base64 本身也是列表
    img_b64 = img_b64[0]
```

**直接写 `result["data"]["image_base64"]` 会报 KeyError 或 TypeError。**

## 音乐 API 端点

```
POST https://api.minimaxi.com/v1/music_generation
```

响应示例（成功）：
```json
{
  "data": {
    "audio": "https://..."
  },
  "extra_info": {
    "music_duration": 108000
  },
  "base_resp": {"status_code": 0}
}
```

> 注意：字段是 `data.audio` 不是 `data.audio_url`。
