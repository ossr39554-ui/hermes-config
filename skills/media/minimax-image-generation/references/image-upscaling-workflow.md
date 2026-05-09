# MiniMax 图片生成 · 技巧与坑

## 1. image_file 可直接传 base64 Data URL（无需公网托管）

MiniMax image-01 的 `image_file` 参数支持直接传 base64 编码的 data URL：

```python
import base64

with open("本地图片.jpg", "rb") as f:
    img_b64 = base64.b64encode(f.read()).decode()

data_url = f"data:image/jpeg;base64,{img_b64}"

payload = {
    "model": "image-01",
    "prompt": "enhance this image",
    "aspect_ratio": "1:1",
    "response_format": "base64",
    "image_file": data_url          # ← 直接传 data URL，不需要先上传到 imgbb/etc
}
```

> ⚠️ 注意：data URL 长度有限制（实测 1 张 641×641 的 JPEG ~80KB 可用），大图建议先压缩或确认 token 够用。

## 2. 本地图片路径含特殊字符时

文件名含空格、括号等字符（如 `_ (3).jpeg`）在 shell 环境下必须加引号：

```bash
# 错误
file "/Users/rosess/Downloads/_ (3).jpeg"   # 括号被 shell 解析

# 正确：整个路径加双引号
file "/Users/rosess/Downloads/_ (3).jpeg"
```

Python `Path()` 和 `open()` 同样建议用完整字符串路径，不依赖 shell 展开。

## 3. 超分辨率 / 超分工作流

**目标分辨率对照：**
| 名称 | 分辨率 | 适用场景 |
|------|--------|---------|
| 2K | 2560×1440 (16:9) / 2560×2560 (1:1) | 标准封面 |
| **4K** | **3840×2160 (16:9) / 3840×3840 (1:1)** | **比赛/高清输出** |

**PIL LANCZOS 放大（不走 MiniMax API）：**

```python
from PIL import Image

img = Image.open("input.jpg").convert("RGB")
w, h = img.size

# ① 中心裁切正方形（如原图非正方形）
if w != h:
    side = min(w, h)
    img = img.crop(((w-side)//2, (h-side)//2, (w+side)//2, (h+side)//2))
    w, h = side, side

# ② LANCZOS 放大到目标分辨率
target = 3840  # 4K / 1:1正方形
img_up = img.resize((target, target), Image.LANCZOS)
img_up.save("output_4k.jpg", quality=95)
img_up.close()
```

> ⚠️ **不要用 MiniMax API 做超分**，PIL LANCZOS 足够快且免费。

## 4. `image_base64` 可能是 list

MiniMax API 返回的 `image_base64` 字段**有时是字符串，有时是 list**。必须兼容处理：

```python
raw = result.get("data", {})
if isinstance(raw, list):        # 有时返回 [{}]
    raw = raw[0] if raw else {}
if not isinstance(raw, dict):
    raw = {}

img_b64 = raw.get("image_base64", "") if isinstance(raw, dict) else ""
if not img_b64:
    raise ValueError(f"No image data: {result}")

if isinstance(img_b64, list):   # 双重保险
    img_b64 = img_b64[0]

img_data = base64.b64decode(img_b64)
```

## 5. prompt 建议

- 图生图（超分/增强）：prompt 越简洁越好，强调"保持原构图、增加细节、提升画质"
- 英文效果通常优于中文
