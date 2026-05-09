# Markdown 歌词文本提取规范

> 从 Markdown 文件（如 `毛不易二创prompt歌词.md`）中批量提取歌曲的曲风 Prompt + 歌词，供 MiniMax Music API 直接调用。
> 本次经验来自：35 首毛不易二创歌曲的批量 TXT 歌词提取（2026-05）。

---

## 标准 Markdown 歌曲块结构

每首歌在 Markdown 中遵循固定格式：

```markdown
## 01 消愁

### 曲风 Prompt

```
Chinese Pop Ballad, melancholic and restrained...
BPM: 70-80 | Key: A minor
```

### 歌词

```
[Verse 1]
深夜的灯火 映着酒杯摇晃
...

[Chorus]
消愁敬你一杯酒
...
```

---
```

**关键点**：
- `## 序号 歌名` 是歌曲块入口
- `### 曲风 Prompt` 后面跟**第一个**代码块 = prompt
- `### 歌词` 后面跟**第二个**代码块 = 歌词

---

## ⚠️ 致命陷阱：代码块匹配顺序

### 错误做法 ❌

```python
# 每个歌曲块有两个代码块（prompt + lyrics）
# re.search(r'```\n(.+?)```', song)  → 永远匹配到第一个（prompt），不是歌词！

lyrics_match = re.search(r'```\n(.+?)```', song, re.DOTALL)
# lyrics_match = prompt 内容 ❌
```

### 正确做法 ✅

```python
import re

# ① 先用歌曲入口锚点分割整篇 MD
parts = re.split(r'\n(?=## \d+)', md)
songs = [p for p in parts if re.match(r'## \d+', p.strip())]

for song in songs:
    header = re.match(r'## (\d+)\s+(.+?)\n', song)
    if not header:
        continue
    num, title = header.group(1), header.group(2)

    # ② 歌词块必须用 "### 歌词" 锚点定位，不能裸匹配
    lyrics_match = re.search(r'### 歌词\n+```\n(.+?)```', song, re.DOTALL)
    if not lyrics_match:
        print(f"⚠️ [{num}] {title} - 歌词块未找到")
        continue
    raw_lyrics = lyrics_match.group(1)
```

---

## ⚠️ 陷阱二：Tag 行去除的贪婪匹配

### 错误做法 ❌

```python
# `\[.+\]` 是贪婪匹配，会跨多行吞掉歌词！
raw_lyrics = lyrics_match.group(1)
for line in raw_lyrics.split('\n'):
    stripped = line.strip()
    if re.match(r'^\[.+\]$', stripped):  # 贪婪：会吞掉所有歌词行！
        continue
```

**实际问题**：当一首歌有多个 `[Verse]` / `[Chorus]` / `[Bridge]` 标签时，`\[.+\]` 从第一个 `[` 一路吞到最后一个 `]`，把中间所有歌词行全部吞掉！

### 正确做法 ✅

```python
lyrics_lines = []
for line in raw_lyrics.split('\n'):
    stripped = line.strip()
    if not stripped:
        continue
    # 非贪婪：每行单独匹配
    if re.match(r'^\[.+\]$', stripped):
        continue  # 跳过 [Verse 1], [Chorus] 等标签行
    lyrics_lines.append(stripped)

lyrics = '\n'.join(lyrics_lines)
```

---

## ⚠️ 陷阱三：Key 调性选用（影响生成质量）

以下调性在 MiniMax API 中**不稳定或不推荐**：

| 不推荐 | 原因 | 推荐替换 |
|--------|------|----------|
| `Ab major`（降A大调） | 4个降号，AI难识别 | `G major` |
| `Eb major`（降E大调） | 3个降号 | `E major` |
| `Db major`（降D大调） | 5个降号 | `D major` |
| `minor`（未指定音高） | 缺少具体音名 | `A minor` / `E minor` |
| `C major / A minor` | 两个调混写 | 只写主调 |

**原则**：优先选用 **C、D、E、G、A 大调** 或 **A、E、D 小调**，无升降号或少升降号。

---

## ⚠️ 陷阱四：Prompt 版权引用

Prompt 中**不得出现**：
- 电影/剧集/原曲名称（如 "Inspired by 无问西东"）
- 艺人名或乐队名（如 "Taylor Swift风格"）
- 商标名

会导致版权问题或 API 拒绝。

---

## 批量 TXT 歌词文件命名规范

```
歌词TXT/
├── 01_消愁.txt
├── 02_像我这样的人.txt
├── 03_不染.txt
...
```

**格式**：每行一句歌词，纯中文，无 `[标签]`，适合音乐播放器直接加载。

---

## 快速验证：行数检查

完整歌词（2.5~3.5分钟）的 TXT 提取结果应满足：

| 检查项 | 合格标准 |
|--------|----------|
| 总行数 | 25~35 行 |
| 无 `[Verse]`、`[Chorus]` 等标签残留 | 100% 清除 |
| 无 `...` 占位符 | 无省略号 |
| 无连续空行 | 空行不超过1个 |

行数 < 15 行说明匹配了错误的代码块（prompt 而非 lyrics）。

---

*经验来源：2026-05 毛不易二创 35 首歌曲批量提取与生成*
