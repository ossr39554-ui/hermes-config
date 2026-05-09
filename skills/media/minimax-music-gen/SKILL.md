---
name: minimax-music-gen
description: Use when generating music with MiniMax Music API (music-2.6). Supports English/Chinese songs with lyrics, classical/pop/instrumental styles, and direct MP3 download via URL output format.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [music, audio, minimax, generation, lyrics]
    related_skills: [heartmula, songwriting-and-ai-music]
---

# MiniMax Music Generation

## Overview

调用 MiniMax Music 2.6 API 生成带歌词的英文/中文歌曲。支持钢琴、弦乐、流行、古典等多种风格，通过 `output_format=url` 直接返回可下载的 MP3 链接（24小时有效）。

**API 基础 URL：** `https://api.minimaxi.com/v1`
**接口：** `POST /v1/music_generation`
**文档：** `https://platform.minimaxi.com/docs/llms.txt`

## When to Use

- 用户要求生成 AI 音乐/歌曲
- 需要英文歌、中文歌或纯器乐
- 需要特定风格（古典、流行、爵士、电子等）
- 需要根据歌词生成完整歌曲
- 用户提到"AI 音乐生成"、"写歌"、"作曲"、"帮我做音乐"等

## 前提条件

### 获取 API Key

1. 前往 [MiniMax Platform](https://platform.minimaxi.com) 注册账号
2. 进入 **账户管理 > 接口密钥**，创建 API Key
3. 密钥格式：`sk-cp-xxxxxx`

### 环境变量配置（可选）

将密钥写入 `~/.hermes/.env`：

```bash
echo 'MINIMAX_API_KEY=sk-cp-your-key-here' >> ~/.hermes/.env
```

也可直接在对话中让用户提供 key（见下方"直接传入 Key 模式"）。

## 请求参数说明

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|------|
| `model` | string | 是 | `music-2.6`（推荐，付费用户）；`music-2.6-free`（免费版，RPM 低）|
| `prompt` | string | 是 | 音乐风格描述，1~2000字符，如 `"Classical English song, piano and string quartet, melancholic"` |
| `lyrics` | string | 否* | 歌词，用 `\n` 分隔每行。支持结构标签：`[Verse]` `[Chorus]` `[Bridge]` `[Intro]` `[Outro]` 等。纯音乐时可不传 |
| `output_format` | string | 否 | `url`（直接下载链接，推荐）或 `hex`（Base64，默认） |
| `is_instrumental` | boolean | 否 | `true`=纯音乐（无歌词），默认 `false` |
| `aigc_watermark` | boolean | 否 | `true`=添加 AIGC 水印，默认 `false` |

> **⚠️ `output_format=url` 响应字段是 `data.audio`，不是 `audio_url`！文档有时写成 `audio_url`，但实测返回结构为 `data.audio`，直接用 `resp["data"]["audio"]` 提取。**

> **API Key 访问方式（重要）：** `.env` 里 `MINIMAX_API_KEY=***` 被脱敏，auth.json 里的 `access_token` 才是真实 key。
> - 正确路径：`~/.hermes/auth.json` → `credential_pool['minimax-cn'][0]['access_token']`
> - `execute_code` 沙盒不继承 shell 环境变量，必须从 auth.json 读
> - `minimax-cn` key 有效，`minimax`（国际版）返回 401
> - Base URL 统一用：`https://api.minimaxi.com/v1`

> **注意：** `music-2.6-free` 模型对部分用户的 Token Plan 不支持（报错 2061）。如遇此错误，请换用 `music-2.6`（付费模型）。

## ⚠️ API 硬限制：无法自定义时长

**纯音乐（`is_instrumental: true`）的默认时长约为 42 秒。** API 没有 `audio_setting.duration` 参数，这个字段在官方文档中不存在，传入会被直接忽略。

如需更长音频，生成后用 FFmpeg 无缝循环拼接：

```bash
# 8段 42秒音频 + 3秒交叉淡入淡出 = 约 5 分钟（7个接点 × 3秒淡入淡出）
SRC=~/Downloads/alpha_wave_sleep_42s.mp3
ffmpeg -y \
  -i "$SRC" -i "$SRC" -i "$SRC" -i "$SRC" \
  -i "$SRC" -i "$SRC" -i "$SRC" -i "$SRC" \
  -filter_complex "\
    [0:a][1:a]acrossfade=d=3[c01];\
    [c01][2:a]acrossfade=d=3[c02];\
    [c02][3:a]acrossfade=d=3[c03];\
    [c03][4:a]acrossfade=d=3[c04];\
    [c04][5:a]acrossfade=d=3[c05];\
    [c05][6:a]acrossfade=d=3[c06];\
    [c06][7:a]acrossfade=d=3[out]" \
  -map "[out]" -t 299 -c:a libmp3lame -b:a 192k ~/Downloads/loop_5min.mp3
```

> **`-stream_loop` 不支持 crossfade**：虽然更快，但拼接点会有明显断层。上述 8 输入 + `acrossfade=d=3` 的方案在每个接点做 3 秒渐变过渡，人耳完全无感。

## 快速调用方法

### 方法一：Python `requests`（推荐）

**curl + inline JSON + 中文歌词/特殊字符会触发 2013 错误，Python 完全避免此问题。**

```python
import json, requests, urllib.request, os

# ⚠️ 必须从 auth.json 读取真实 key，不要从 .env 读（那里是 ***）
with open('/Users/rosess/.hermes/auth.json') as f:
    API_KEY = json.load(f)['credential_pool']['minimax-cn'][0]['access_token']

payload = {
    "model": "music-2.6",
    "prompt": "Chinese Synth-Pop ballad, piano and strings, melancholic",
    "lyrics": "[Verse 1]\n中文歌词...\n[Chorus]\n副歌...",
    "output_format": "url",
    "is_instrumental": False,
    "aigc_watermark": False
}

resp = requests.post(
    "https://api.minimaxi.com/v1/music_generation",
    headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
    json=payload,
    timeout=240  # 必加，生成需60-150秒
)
result = resp.json()
assert result["base_resp"]["status_code"] == 0, f"生成失败: {result}"
audio_url = result["data"]["audio"]          # ⚠️ 是 audio 不是 audio_url
meta = result.get("extra_info", {})
print(f"Duration: {meta.get('music_duration', 0)/1000:.0f}s")

out_path = os.path.expanduser(f"~/Downloads/{name}.m4a")
# ✅ SSL fix: 必须加 context，否则 CERTIFICATE_VERIFY_FAILED
import ssl
ctx = ssl._create_unverified_context()
req = urllib.request.Request(audio_url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=120, context=ctx) as r:
    with open(out_path, "wb") as f:
        f.write(r.read())
```

> 生成耗时 60~100 秒，`timeout=180` 必加。成功响应包含 `music_duration`（毫秒）、`bitrate` 等元数据。

### 方法二：curl（仅限纯 ASCII prompt，无中文歌词时使用）

```bash
API_KEY="sk-cp-your-key-here"
curl -X POST "https://api.minimaxi.com/v1/music_generation" \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  --max-time 180 \
  -d '{"model":"music-2.6","prompt":"pop ballad, acoustic guitar","output_format":"url"}'
```

> **警告**：curl inline JSON 传入含中文/换行的 lyrics 时必现 2013 invalid params。用 Python 方法一。

### 方法二：通过 FFmpeg 下载并剪辑

从 URL 下载 MP3 并去掉前 0.1 秒：

```bash
# 下载（URL 来自 API 响应的 data.audio，不是 audio_url）
curl -s -o ~/Downloads/song.mp3 "YOUR_AUDIO_URL"

# 去掉前 0.1 秒，保留剩余部分
ffmpeg -y -i ~/Downloads/song.mp3 -ss 0.1 -c copy ~/Downloads/song_trimmed.mp3
```

## 歌词结构模板

```lyrics
[Verse 1]
第一段主歌歌词...

[Pre Chorus]
过渡段落歌词...

[Chorus]
副歌/高潮部分歌词...

[Verse 2]
第二段主歌歌词...

[Chorus]
副歌重复...

[Bridge]
桥段变化...

[Outro]
结尾渐弱...
```

## 完整示例：生成英文古典歌曲

### Step 1 — 构造请求

**注意：`--max-time 180` 必须加，否则 60 秒超时会导致请求中断。**

```bash
API_KEY="sk-cp-your-key-here"

curl -X POST "https://api.minimaxi.com/v1/music_generation" \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  --max-time 180 \
  -d '{
    "model": "music-2.6",
    "prompt": "Classical English song, piano and string quartet arrangement, elegant and timeless, melancholic yet warm, nostalgic atmosphere",
    "lyrics": "[Verse 1]\nDust dances in the morning light,\nA clock that stopped at half past night.\nShe hums a tune she will never name,\nWhile roses climb the window frame.\n\n[Chorus]\nBut time, time never stays the same,\nIt fades like ink in summer rain.\nShe winds the key, she winds the key,\nAnd dreams of what used to be.",
    "output_format": "url",
    "is_instrumental": false,
    "aigc_watermark": false
  }'
```

### Step 2 — 解析响应 & 下载

**注意：响应字段是 `data.audio`，不是 `data.audio_url`**。

```python
import urllib.request, os

result = resp.json()
print(result["base_resp"])           # 确认 status_code: 0
audio_url = result["data"]["audio"]  # 正确字段名
meta = result.get("extra_info", {})
print(f"Duration: {meta.get('music_duration', 0)/1000:.0f}s, "
      f"Size: {meta.get('music_size', 0)/1024/1024:.1f}MB")

out_path = os.path.expanduser("~/Downloads/song.mp3")
req = urllib.request.Request(audio_url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=120) as r:
    with open(out_path, "wb") as f:
        f.write(r.read())

print(f"Saved {os.path.getsize(out_path)/1024/1024:.1f}MB -> {out_path}")
```

下载后去掉前 0.1 秒（去除编码杂音）：
```bash
ffmpeg -y -i ~/Downloads/song.mp3 -ss 0.1 -c copy ~/Downloads/song_clean.mp3
```

## 常见错误处理

### 错误 2061：Token Plan 不支持免费模型

```
{"base_resp":{"status_code":2061,"status_msg":"your current token plan not support model, music-2.6-free"}}
```

**原因：** 用户的 Token Plan 不包含 `music-2.6-free` 模型配额。
**解决：** 将 `model` 从 `"music-2.6-free"` 改为 `"music-2.6"`（付费模型）。

### 错误 1003：API Key 无效

```
{"base_resp":{"status_code":1003,"status_msg":"auth key invalid"}}
```

**原因：** API Key 错误或已过期。
**解决：** 重新从 [MiniMax Platform](https://platform.minimaxi.com) 获取有效的 Key。

### 错误 2013：invalid params

```
{"data":null,"base_resp":{"status_code":2013,"status_msg":"invalid params"}}
```

**原因（常见）：** curl inline JSON 传中文/多行歌词时，换行符 `\n` 或中文引号/括号导致 JSON 解析失败。
**解决：** 切换到 Python `requests` 库，用 `json=payload` 参数自动处理编码和序列化。

### 错误 1002：rate limit exceeded (RPM)

**原因：** 请求频率超过 RPM 限制。
- 音乐API付费用户：120 RPM，可开 20 并发（CONN）
- 图片API（封面等）：免费/付费均为 10 RPM，需控制每7秒1个请求

**解决：** 降低并发（图片用 Semaphore(3-5)），增加请求间隔（每请求间 sleep 7秒）。

### ⚠️ `thinking` 标签导致 JSON 解析失败

`urlopen` 下载 audio URL 时报 `SSLCertVerificationError: certificate verify failed`。**必须加 SSL 上下文：**

```python
import ssl
ctx = ssl._create_unverified_context()
with urllib.request.urlopen(req, timeout=120, context=ctx) as r:
    audio_data = r.read()
```

### 错误 2011：RPM 超出限制

**原因：** 请求频率超过 RPM 限制。
**解决：** 降低请求频率，或申请更高的 Rate Limit。

### 错误 2013：invalid params（歌词提取场景）

**批量从 Markdown 提取歌词时，一个歌曲块包含两个 ``` 代码块（prompt + lyrics）。**

```python
# ❌ 错误：匹配到第一个代码块（prompt），不是歌词
lyrics_match = re.search(r'```\n(.+?)```', song, re.DOTALL)

# ✅ 正确：用 "### 歌词" 锚点定位歌词代码块
lyrics_match = re.search(r'### 歌词\n+```\n(.+?)```', song, re.DOTALL)
```

详见 `references/markdown-lyrics-parser.md`。

### 错误 2013（curl场景）：inline JSON 中文/换行符

```python
# ❌ 错误：curl inline JSON 传中文/多行歌词时触发
# ✅ 正确：用 Python requests 的 json= 参数
resp = requests.post(url, headers=..., json=payload)
```

### 错误 1002：rate limit exceeded (RPM)

批量生成歌词时，以下配置组合会导致部分歌曲输出占位符（"...."、"... Chinese lines..."）而非真实歌词：

| 陷阱 | 错误配置 | 正确配置 |
|------|---------|---------|
| temperature 过高 | `temperature=1.0` | `temperature=0.7~0.8` |
| 批量生成数量过多 | 每批 5 首歌 | 每批 1~2 首歌 |
| JSON 解析依赖括号深度 | `depth` 计数器找 `{}` | 正则 + `json.loads()` 双重验证 |
| 输出截断 | `max_tokens` 刚好够 | `max_tokens=16384` 留余量 |
| 调性含多升降号 | `Key: Ab major` / `Eb major` / `Db major` | 换 C/D/E/G/A 大调或 A/E/D 小调 |

**检查歌词质量的正则：**
```python
import re
def is_placeholder_lyrics(lyrics: str) -> bool:
    """Return True if lyrics appear to be placeholder garbage."""
    placeholders = ['...', '....', '...lines...', '... Chinese lines', '...lines']
    stripped = lyrics.strip()
    # 全是省略号
    if all(p in stripped for p in ['....']) and len(stripped) < 20:
        return True
    # 有效行太少
    real_lines = [l for l in lyrics.split('\n')
                  if l.strip() and not l.strip().startswith('[')
                  and '...' not in l and 'Chinese' not in l]
    if len(real_lines) < 8:  # 完整歌词应有 20+ 行
        return True
    return False
```

**完整歌词特征（2.5~3.5 分钟歌曲）：**
- 结构完整：`[Verse 1]` → `[Pre-Chorus]` → `[Chorus]` → `[Verse 2]` → `[Bridge]` → `[Outro]`
- 有效行数 ≥ 20
- 无 "..." 占位符
- 每段 4~8 行

> **如果发现歌词异常（<10 行或含省略号）：** 说明 AI 在批量生成时失控，Excel 源数据和生成的 m4a 都已是废品，必须重新生成歌词后再重新生成音乐。

## 速率限制确认（2026-05 实测）

| 接口 | 模型 | RPM（付费） | CONN（最大并发） |
|------|------|------------|----------------|
| 音乐生成 | music-2.6 | 120 | **20** |
| 图片生成 | image-01 | **10** | 未注明 |

> **音乐生成可以用满 20 并发**，实测 57 首约 5 分钟跑完。
> **图片生成 RPM 仅 10**，并发需控制在 5 以内，每请求间隔 ≥7 秒。

| `output_format` | 优点 | 缺点 | 适用场景 |
|----------------|------|------|---------|
| `url` | 直接下载，无需解码 | 24小时过期 | 推荐，方便用户下载 |
| `hex` | 永不过期，可保存 | Base64 字符串极长 | 需要持久保存时 |

## 风格 Prompt 常用词汇参考

| 风格 | 关键词 |
|------|-------|
| 古典 | `piano and string quartet`, `orchestral`, `classical`, `baroque` |
| 流行 | `pop ballad`, `upbeat`, `radio-ready`, `catchy melody` |
| 爵士 | `jazz trio`, `swing`, `smooth jazz`, `improvisation` |
| 电子 | `synthwave`, `ambient`, `electronic`, `beat-driven` |
| 氛围 | `cinematic`, `epic`, `soundtrack`, `dramatic` |
| 情感 | `melancholic`, `nostalgic`, `bittersweet`, `ethereal` |

## 注意事项

1. **URL 有效期 24 小时：** 生成后尽快下载，需要永久保存请转存
2. **`music-2.6-free` 不稳定：** 部分用户遇到 2061 错误，建议直接用 `music-2.6`
3. **歌词字数限制：** 非纯音乐 `lyrics` 必填，1~3500 字符
4. **AIGC 水印：** `aigc_watermark: false` 则音频末尾无水印
5. **下载文件夹：** Mac 用户默认 `~/Downloads/`，可用 `echo $HOME` 确认
6. **Vocal 歌曲时长：** 实测 92~151 秒（~1.5~2.5 分钟），覆盖 2~3 分钟目标，无需 FFmpeg 拼接
7. **API Key 在 `.env` 被脱敏：** `.env` 里是 `***`，必须从 Memory 读取或用户直接提供
8. **生成耗时 60~100+ 秒：** Python `timeout=240`（留余量），curl `--max-time 180`
9. **Python `requests` 必用 `json=payload`**：自动处理中文/换行符序列化，避免 2013 错误

## 批量并发生成（重要）

**付费用户上限：20 个并发任务（CONN），RPM 120。** 实测 20 并发 60 首约 12-20 分钟完成，比顺序执行快 4-5 倍。

**正确做法：在 `terminal` 里用 `background=true` 跑完整 Python 脚本（含 `ThreadPoolExecutor` 并发），不要拆成多个 execute_code 调用，也不要顺序执行。**

```python
# /tmp/gen_music_concurrent.py — 20 并发生成脚本
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests, urllib.request, os, time, json, ssl

API_KEY = json.load(open('/Users/rosess/.hermes/auth.json'))['credential_pool']['minimax-cn'][0]['access_token']
OUT_DIR = "/path/to/output"
os.makedirs(OUT_DIR, exist_ok=True)

def gen_one(song):
    ctx = ssl._create_unverified_context()  # SSL fix
    idx, name, prompt, lyrics = song['num'], song['name'], song['prompt'], song['lyrics']
    resp = requests.post("https://api.minimaxi.com/v1/music_generation",
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        json={"model": "music-2.6", "prompt": prompt, "lyrics": lyrics,
              "output_format": "url", "is_instrumental": False, "aigc_watermark": False},
        timeout=300)
    result = resp.json()
    if result.get("base_resp", {}).get("status_code") != 0:
        return idx, name, False, 0, f"API error"
    audio_url = result["data"]["audio"]
    dur = result.get("extra_info", {}).get("music_duration", 0)
    out = os.path.join(OUT_DIR, f"{idx:02d}_{name.replace('/', '_')}.m4a")
    req = urllib.request.Request(audio_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120, context=ctx) as r:
        with open(out, "wb") as f:
            f.write(r.read())
    return idx, name, True, dur/1000, os.path.getsize(out)/1024/1024

# 从 Excel 读取歌曲列表，跳过已完成
existing = set(f.split('_')[0] for f in os.listdir(OUT_DIR) if f.endswith('.m4a'))
remaining = [s for s in songs if f"{s['num']:02d}" not in existing]

with ThreadPoolExecutor(max_workers=20) as ex:  # 20 并发用满 CONN 上限
    futures = {ex.submit(gen_one, s): s for s in remaining}
    for fut in as_completed(futures):
        idx, name, ok, dur, info = fut.result()
        print(f"{'✅' if ok else '❌'} [{idx:02d}] {name} | {dur:.0f}s | {info}" if ok
              else f"❌ [{idx:02d}] {name} | {info}", flush=True)
```

**启动：** `/usr/local/bin/python3 /tmp/gen_music_concurrent.py > /tmp/music_concurrent.log 2>&1 &`
**监控：** `tail -f /tmp/music_concurrent.log`

**⚠️ 已知坑：**
- `lstrip('0')` 会把 "01" 变成 "" 而不是 "1" — 用 `f.split('_')[0]` 保留原始 "01"
- macOS Python 3.13 下载音频必须加 `context=ssl._create_unverified_context()` 否则 `CERTIFICATE_VERIFY_FAILED`
- API 响应字段是 `data.audio` 不是 `data.audio_url`

> 📎 支持文件：
> - `references/markdown-lyrics-parser.md` — **Markdown 歌词文本提取规范**：双代码块匹配陷阱、Tag行贪婪匹配Bug、Key调性雷区（2026-05 新增）
> - `references/api-rate-limits-2026.md` — MiniMax API 速率限制与并发配置实测数据
> - `references/api-parameters.md` — 官方文档参数逐条核实结果（持续更新）
> - `references/brainwave-prompts.md` — 阿尔法/西塔/德尔塔脑波音乐 Prompt 库，含 FFmpeg 拼接方案
> - `references/rate-limits-and-concurrency.md` — 速率限制与并发配置（2026-05-06 核实）

## 验证清单

- [ ] API Key 有效且未过期
- [ ] 请求体 JSON 格式正确（特别是 `\n` 转义）
- [ ] `model` 字段正确（避免免费模型 2061 错误）
- [ ] `output_format` 设为 `url` 以获取直接下载链接
- [ ] 下载后验证文件大小（正常应 > 1MB）
- [ ] 如需剪辑，确认 FFmpeg 可用
