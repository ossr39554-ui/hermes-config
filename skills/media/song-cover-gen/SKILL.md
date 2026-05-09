---
name: song-cover-gen
description: 根据歌曲信息（歌名、主题、风格、人声）生成 AI 音乐封面图。使用 MiniMax image-01 文生图，输出 1:1 正方形封面图。触发词：生成封面、歌曲封面、音乐封面、AI封面、帮我做封面。
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [music, cover, image, minmax-image, album-art]
---

# 歌曲封面生成技能

## 功能

根据歌曲的元信息（歌名、主题、风格、情绪）生成具有电影感/艺术感的音乐封面图，适配音乐播放器封面尺寸（正方形 1:1）。

## 输入

每次调用需提供以下信息（可从 Excel 读取或用户直接描述）：
- `song_name`: 二创歌曲名，如《各自安好》
- `original_song`: 原曲名，如"其实"
- `theme`: 二创主题，如"分手后释然成长"
- `style`: 音乐风格，如"Acoustic Pop"
- `vocal`: 人声类型，如"Female vocals"
- `mood`: 情绪关键词，如"warm, hopeful, bittersweet"
- `output_dir`: 输出目录（默认目标文件夹）

## Prompt 构造规则

封面 prompt 英文优先，包含以下元素：
1. **主体意象**：根据主题抽象出一个核心视觉符号（如"风"→ wind，"光"→ light，"雪"→ snow）
2. **色彩基调**：暖色（温情主题）vs 冷色（释然/放手主题）vs 粉紫（浪漫主题）
3. **构图风格**：cinematic, atmospheric, minimalist, dreamy 等
4. **避免文字**：不包含任何文字、歌词、歌曲名
5. **比例**：始终使用 `aspect_ratio: "1:1"`

### Prompt 模板

```
[主体意象], [色彩基调], [构图风格], [情绪氛围], [细节元素], album cover, music single cover, high quality, photorealistic, 4K
```

### 主题 → 意象映射参考

| 主题 | 英文意象 Prompt |
|------|----------------|
| 释然成长/放手 | warm golden light, silhouette walking away, open road |
| 自我救赎/找回自我 | floating fragmented mirror shards, ethereal glow, self-portrait abstract |
| 勇敢表白/不再暧昧 | two silhouettes facing each other, soft pink/blue gradient, tender |
| 陪伴/日常温暖 | cozy window light, two coffee cups, intimate close-up |
| 温暖祝福/雪景回忆 | snowy evening, warm street lamp, footprints in snow |
| 命运缘分/相遇 | starry sky, two paths converging, mystical light beam |
| 自由/如风 | wind through open fields, flowing fabric, light and shadow |
| 流浪/独行 | lone traveler on endless road, golden hour, cinematic |
| 错过/过客/释怀 | empty train platform, fading footprints, muted tones |
| 暗恋/暧昧 | backlit silhouette, cherry blossoms, soft focus |

## 输出

在 `output_dir` 下生成 `{序号}_{歌名}_cover.jpg`，如 `01_各自安好_cover.jpg`。

## ⚠️ 并发限制（关键）

MiniMax 图片生成 API 的 RPM 限制为 **10 RPM**（实测）。免费和付费用户均为 10。
- **禁止用 ThreadPoolExecutor 并发** — 20并发会导致大量 RPM limit 报错
- **正确做法**：顺序执行，每请求间隔 ≥7 秒
- 示例脚本中 `time.sleep(7)` 必须加
- 如需批量生成 60 张封面：分批次，每批≤10张，每批间隔 60 秒以上

## 调用示例

```python
import base64, requests, os
from pathlib import Path

API_KEY = "sk-cp-OSuXWHS-tD2bnwDCbA-nuJJ3BzmH4JgM8QWGcJYI407JXy_W6-FE9x2thXQH9lF4Gdnz_QApJLRWn1v3jb4N3-5vW95uc4xxWYYFw35Dpvdzd6ASIakJAMk"

def gen_cover(song_name, theme, style, mood, output_dir, aspect_ratio="1:1"):
    # 构造 prompt
    prompt = f"{get_cover_prompt(theme, mood)}, album cover, music single cover, high quality, photorealistic, 4K"
    
    url = "https://api.minimaxi.com/v1/image_generation"
    headers = {"Authorization": f"Bearer {API_KEY}"}
    payload = {
        "model": "image-01",
        "prompt": prompt,
        "aspect_ratio": aspect_ratio,
        "response_format": "base64",
    }
    
    resp = requests.post(url, headers=headers, json=payload)
    resp.raise_for_status()
    
    img_b64 = resp.json()["data"]["image_base64"]
    out_path = Path(output_dir) / f"{song_name}_cover.jpg"
    out_path.write_bytes(base64.b64decode(img_b64))
    print(f"✅ {out_path}")
    return out_path

def get_cover_prompt(theme, mood):
    # 根据主题返回核心视觉描述（英文）
    prompts = {
        "释然成长": "warm golden hour light, silhouette of person walking on open road, soft bokeh background, hopeful and peaceful atmosphere, cinematic",
        "自我救赎": "ethereal glowing figure emerging from darkness, floating light particles, abstract and atmospheric, self-discovery mood, cinematic",
        "勇敢表白": "two silhouettes facing each other in soft pink and blue twilight, tender and romantic, close proximity, dreamy atmosphere, cinematic",
        "陪伴": "cozy window with soft warm light, two coffee cups on windowsill, intimate and warm, golden tones, minimalist composition",
        "温暖祝福": "snowy evening street, warm golden lamplight, soft footprints in snow, nostalgic and bittersweet, wintry warmth, cinematic",
        "命运缘分": "starry night sky with converging light beams, two silhouettes at crossroads, mystical and magical, fate theme, cinematic",
        "自由": "wind blowing through open golden fields, flowing fabric and grass, light and shadow play, liberating and free, cinematic",
        "流浪": "lone traveler on endless desert road at golden hour, wide cinematic landscape, wandering and introspective mood, cinematic",
        "错过释怀": "empty train platform at dusk, fading footprints in mist, muted blue and grey tones, melancholic yet peaceful, cinematic",
        "暗恋": "backlit silhouette against cherry blossom tree, soft pink petals falling, longing and tender, dreamy and ethereal, cinematic",
    }
    return prompts.get(theme, "abstract music cover, artistic, atmospheric, high quality")
```

- `requests`
- `PIL`（Pillow，用于 4K 超分）
- `Python 3.8+`
- MiniMax API Key（有效期内）

## 4K 超分

MiniMax image-01 标准输出为 1024×1024。如需 4K（3840×3840），用 PIL LANCZOS 算法在本地放大，不消耗 API token：

```python
from PIL import Image

img = Image.open("cover_1024.jpg").convert("RGB")
img_up = img.resize((3840, 3840), Image.LANCZOS)
img_up.save("cover_4k.jpg", quality=95)
```
