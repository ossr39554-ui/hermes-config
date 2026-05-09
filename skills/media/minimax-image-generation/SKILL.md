---
name: minimax-image-generation
description: MiniMax 图片生成 API（文生图 / 图生图）。当用户提到生成图片、AI绘图、文生图、图生图、以图生图、保持角色一致等时触发。
triggers:
  - 生成图片
  - AI绘图
  - 文生图
  - 图生图
  - 以图生图
  - 保持角色一致
  - minimax图片
  - MiniMax图片
---

# MiniMax 图片生成

## 基础信息

- **API 端点**: `https://api.minimaxi.com/v1/image_generation`
- **模型**: `image-01`
- **认证**: `Authorization: Bearer {api_key}`
- **返回格式**: base64，需要 `base64.b64decode()` 解码

## 核心用法

### 1. 文生图（text-to-image）

```python
import base64, requests, os

url = "https://api.minimaxi.com/v1/image_generation"
headers = {"Authorization": f"Bearer {os.environ['MINIMAX_API_KEY']}"}

payload = {
    "model": "image-01",
    "prompt": "men Dressing in white t shirt, full-body stand front view image :25, outdoor, Venice beach sign, full-body image, Los Angeles, Fashion photography of 90s, documentary, Film grain, photorealistic",
    "aspect_ratio": "16:9",   # 可选: 1:1, 16:9, 9:16
    "response_format": "base64",
}

resp = requests.post(url, headers=headers, json=payload)
resp.raise_for_status()

images = resp.json()["data"]["image_base64"]
for i, img_b64 in enumerate(images):
    with open(f"output-{i}.jpeg", "wb") as f:
        f.write(base64.b64decode(img_b64))
```

### 2. 图生图 / 角色一致性（image-to-image）

通过 `subject_reference` 传入参考图URL，保持角色主体特征：

```python
payload = {
    "model": "image-01",
    "prompt": "女孩在图书馆的窗户前，看向远方",
    "aspect_ratio": "16:9",
    "subject_reference": [
        {
            "type": "character",
            "image_file": "https://cdn.example.com/ref.jpg",
        }
    ],
    "response_format": "base64",
}
```

- `type`: 目前仅支持 `"character"`（角色）
- `image_file`: 支持网络图片 URL

## 常用参数

| 参数 | 说明 | 可选值 |
|------|------|--------|
| `model` | 模型名 | `"Image-01"` |
| `prompt` | 图片描述文本 | 任意字符串，越详细越好 |
| `aspect_ratio` | 图片比例 | `"1:1"`, `"16:9"`, `"9:16"` |
| `response_format` | 返回格式 | `"base64"` 或 `"url"` |
| `subject_reference` | 参考图列表 | 见上方图生图用法 |

## ⚠️ 人脸回避规则（默认必须遵守）

**默认情况下，prompt 中禁止出现可识别的人脸。** 用以下方式替代：

- ✅ 允许：`silhouette`（剪影）、`backlit figure`（逆光人影）、`human shadow`、`close-up of hands`、`no visible face`
- ✅ 允许：`a lone traveler`（远景/大场景，人物占比极小）、`overhead shot`、`wide cinematic landscape`
- ✅ 允许：`photorealistic album cover style`（专辑封面美学）、`abstract emotional imagery`
- ❌ 禁止：`portrait`、`face close-up`、`person smiling`、`character portrait`
- ❌ 禁止：`young man`、`woman in red dress` 等具体人物描述（除非用户明确要求）

**例外**：用户明确说"要有人脸"、"加入人物肖像"时，才可在 prompt 中加入人物描述。

## 完整 Python 脚本模板

```python
import base64, requests, os
from pathlib import Path
from PIL import Image

MINIMAX_API_KEY = "..."  # 从 ~/.hermes/auth.json 读取
OUTPUT_DIR = Path("~/Downloads").expanduser()

# ⚠️ 人脸回避检查（默认强制执行）
FACE_BAN = ["portrait", "face close-up", "person smiling", "character portrait",
            "young man", "woman in red dress", "face visible", "human face"]
def check_no_face(prompt):
    for ban in FACE_BAN:
        if ban.lower() in prompt.lower():
            raise ValueError(f"Prompt 违反人脸回避规则: '{ban}'")

def generate_image(prompt, aspect_ratio="1:1", subject_ref=None, out_dir=None,
                  upscale=True, timeout=60):
    """Album cover 默认 aspect_ratio=1:1，人脸回避默认开启"""
    check_no_face(prompt)  # 默认禁止人脸

    url = "https://api.minimaxi.com/v1/image_generation"
    headers = {"Authorization": f"Bearer {MINIMAX_API_KEY}"}

    payload = {
        "model": "image-01",
        "prompt": prompt,
        "aspect_ratio": aspect_ratio,   # 专辑封面默认 "1:1"
        "response_format": "base64",
    }
    if subject_ref:
        payload["subject_reference"] = subject_ref

    resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
    resp.raise_for_status()

    # ⚠️ data 字段类型不固定，必须兼容处理
    raw = resp.json().get("data", {})
    if isinstance(raw, list):
        raw = raw[0] if raw else {}
    if not isinstance(raw, dict):
        raw = {}
    img_b64 = raw.get("image_base64", "")
    if isinstance(img_b64, list):
        img_b64 = img_b64[0]

    path = out_dir / "cover.jpg"
    path.write_bytes(base64.b64decode(img_b64))

    # 超分到 4K（3840x3840）
    if upscale:
        with Image.open(path) as img:
            big = img.resize((3840, 3840), Image.LANCZOS)
            big.save(path, 'JPEG', quality=95)
            big.close()
    return str(path)
# --- 使用示例 ---
# 文生图
paths = generate_image(
    prompt="穿着白色T恤的男生站在洛杉矶街头，复古时尚摄影风格，电影颗粒感",
    aspect_ratio="16:9"
)

# 图生图（角色一致性）
paths = generate_image(
    prompt="女孩在图书馆的窗户前，看向远方",
    aspect_ratio="16:9",
    subject_ref=[{
        "type": "character",
        "image_file": "https://example.com/ref.jpg",
    }]
)
```

> 📎 支持文件：
> - `references/image-upscaling-workflow.md` — 超分辨率 + 扩图（1:1 → 2K）完整工作流，含 base64 data URL 传图技巧
> - `references/batch-image-gen-workflow.md` — 批量封面生成完整流程（含三端同步重命名、监控调试、并发踩坑实录）

## 踩坑提醒

- prompt 越详细效果越好，英文优先
- `response_format` 写 `"url"` 时直接返回图片链接，无需 base64 解码
- 图生图参考图需要网络可访问的 URL，不支持本地上传

### ⚠️ `data` 字段类型不固定（易错）

图片 API 返回的 `data` 可能是 `dict` 也可能是 `list`，直接写 `result["data"]["image_base64"]` 会报 KeyError 或 TypeError。**必须兼容处理：**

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

### ⚠️ 图片 API 速率限制

**RPM：10（付费用户）**，远比音乐 API（120 RPM）低。

**安全并发配置（关键 — 见下方踩坑）：**
```python
import threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed

sem = threading.Semaphore(5)   # 降并发保安全

def gen_cover(item):
    sem.acquire()
    try:
        # ... API call ...
        # ⚠️ 任何提前 return 会跳过 finally 之外的动作
        if error:
            return False, "API错误"
        return True, "OK"
    except Exception as e:
        return False, str(e)
    finally:
        sem.release()          # ← 必须放在 finally 内部！
        time.sleep(7)          # ← 也放在 finally 内，确保每次都执行

with ThreadPoolExecutor(max_workers=5) as ex:
    futures = {ex.submit(gen_cover, item): item for item in items}
    for fut in as_completed(futures):
        ok, info = fut.result()
        print(f"{'✅' if ok else '❌'} {info}", flush=True)  # 后台进程必须 flush=True
```

### ⚠️ 并发 Semaphore 三大死锁陷阱

**陷阱1（本次session发现）：`sem.release()` 放在 `finally` 外面**

```python
# ❌ 错误：return 跳过 sem.release()，5个槽耗尽后永久死锁
try:
    ...
    return ok, info
finally:
    time.sleep(7)          # 只有 sleep，没有 release！
# sem.release() 在这里 → 永远执行不到
```

症状：进程运行正常（不崩溃），但文件数停在 N（等于并发数），不再增长。调试方法：
```bash
ls -lt output_dir/ | head -5   # 看最新文件时间
ps aux | grep python             # 进程还在，疑似卡死
# 解决：kill 进程，修复代码，重跑
```

```python
# ✅ 正确：sem.release() 和 time.sleep() 都在 finally 内
finally:
    sem.release()
    time.sleep(7)
```

**陷阱2：RPM计算错误导致超额**

MiniMax image API RPM=10，但槽位不等于 RPM。若并发=10、间隔=6秒 → 10×(1/6)=1.67 req/s × 60s=100 RPM，超额被限流。

安全公式：`并发数 × (1/间隔秒数) × 60s ≤ RPM × 0.8`
- RPM=10, 并发=5 → 间隔 ≥ 7s ✅
- RPM=10, 并发=10 → 间隔 ≥ 12s ✅

**陷阱3：ThreadPoolExecutor 吞掉 try/except 中的 return 值**

`fut.result()` 会重新抛出异常，若 `gen_cover` 内部未捕获，进程会崩溃。
务必在 `gen_cover` 内部 try/except 捕获所有异常再 return，避免子线程异常扩散。

---

### ⚠️ PIL LANCZOS 超分到 4K

MiniMax image-01 默认输出 1024×1024，需要本地超分到 4K：

```python
from PIL import Image

img = Image.open(path).convert("RGB")
if img.size[0] < 3840:
    img_up = img.resize((3840, 3840), Image.LANCZOS)
    img_up.save(path, 'JPEG', quality=95)
    img_up.close()
img.close()
```
