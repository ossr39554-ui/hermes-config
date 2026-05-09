---
name: ai-music-full-pipeline
description: AI音乐一条龙打包制作：读取Excel中的歌曲信息 → 生成AI音乐音频 → 导出歌词TXT → 生成歌曲封面图。触发词：AI音乐一条龙、AI音乐打包、AI音乐制作全部、AI音乐完整版。
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [music, ai-music, pipeline, automation, workflow]
---

# AI 音乐一条龙打包制作

## 功能概述

全自动批量生成 AI 音乐作品包，涵盖以下四个步骤：

```
Excel文件 → ①音乐生成 → ②歌词TXT → ③封面图 → 最终交付包
```

## 完整流程

### ① 读取 Excel 获取歌曲信息

从 Excel 文件的各工作表读取：
- `歌名（二创）`
- `prompt`（英文音乐描述，含风格/BPM/人声）
- `lyrics`（中文歌词）

**注意**：读取 Excel 时，同一序号对应的工作表可能因排序原因不在连续位置，需按序号字段（01~10）排序后再依次处理。

### ② 生成 AI 音乐（MiniMax music-2.6）

对每首歌：
1. 调用 `POST /v1/music_generation`，payload 含 `model`, `prompt`, `lyrics`，`output_format: "url"`
2. 等待 60~150 秒（API 生成时间）
3. 从响应 `data.audio` 取 URL，下载为 `.m4a` 文件
4. 文件命名：`{序号}_{二创歌名}.m4a`

**API Key**: 从 Memory 读取 MiniMax API Key
**并发控制**: MiniMax 付费用户 120 RPM + 20 并发，默认 **10 并发全开**，每首提交间隔 2 秒，直接提交无需等待上一批完成。2 并发是错误示范，必须避免。

**封面图重试策略**：image-01 有小概率超时（60s）或返回损坏数据，失败时用 **timeout=90** 重试 3 次，隔 10 秒再试。单张封面失败不阻塞其他封面。

### ③ 导出歌词 TXT

对每首歌：
1. 从 Excel 读取 `lyrics` 内容，或从 markdown 文件提取（见下方"歌词提取 regex"）
2. 移除所有结构标签（`[Verse]` `[Chorus]` 等），保留纯歌词正文
3. 每句歌词单独一行，段落间保留最多一个空行
4. 文件命名：`{序号}_{二创歌名}.txt`

**歌词从 markdown 提取时的 regex（歌词写在 ``` 代码块内）：**
```python
lyrics_m = re.search(r'### 歌词\n\n```\n(.*?)```', song_block, re.DOTALL)
raw_lyrics = lyrics_m.group(1)

# 清理：去掉 [标签]，保留正文，空行压缩
lines = raw_lyrics.split('\n')
compressed = []
prev_empty = False
for line in lines:
    stripped = line.strip()
    if stripped.startswith('['):       # 跳过 [Verse] [Chorus] 等结构标签
        continue
    if stripped == '':
        if not prev_empty:
            compressed.append('')
        prev_empty = True
    else:
        compressed.append(stripped)
        prev_empty = False

# 去掉首尾空行
while compressed and compressed[0] == '':  compressed.pop(0)
while compressed and compressed[-1] == '':   compressed.pop()
lyrics_text = '\n'.join(compressed)
```

**文件名 sanitize（防斜杠问题）：**
```python
safe_title = title.replace('/', '_').replace('\\', '_')
filename = f"{song_num:02d}_{safe_title}.txt"
```

### ④ 生成歌曲封面图（MiniMax image-01）

对每首歌：
1. 根据 `二创主题` 匹配视觉意象（见下方映射表）
2. 构造英文 prompt，比例固定 `1:1`
3. 调用 `POST /v1/image_generation`，`response_format: "base64"`
4. 解码保存为 `.jpg`
5. 文件命名：`{序号}_{二创歌名}_cover.jpg`

**主题 → 封面意象映射**：

| 二创主题 | 英文封面意象 |
|---------|------------|
| 释然成长 | warm golden hour, silhouette walking on open road, soft bokeh, hopeful |
| 自我救赎 | ethereal glowing figure emerging from darkness, floating light particles |
| 勇敢表白 | two silhouettes facing each other, pink-blue twilight, tender and romantic |
| 陪伴 | cozy window light, two coffee cups, intimate warm golden tones |
| 温暖祝福 | snowy evening, warm lamplight, footprints in snow, nostalgic warmth |
| 命运缘分 | starry sky, converging light beams, two silhouettes at crossroads |
| 自由 | wind through open golden fields, flowing fabric, liberating |
| 流浪 | lone traveler on endless road, golden hour, cinematic wide landscape |
| 错过释怀 | empty train platform at dusk, fading footprints, muted blue-grey tones |
| 暗恋 | backlit silhouette, cherry blossoms, soft pink petals, dreamy |

**Prompt 模板**：
```
{[意象]}, cinematic, album cover, music single cover, high quality, photorealistic, 4K
```

**⚠️ 人脸回避规则（必须遵守）**：默认禁止出现可识别人脸，用剪影（silhouette）、逆光人影（backlit figure）、远景全局等替代。详见 `minimax-image-generation` skill 的人脸回避规则。

## 输入

用户只需提供：
1. **Excel 文件路径**（含 prompt 和 lyrics 的工作簿）
2. **输出文件夹路径**（默认与 Excel 同目录）

> 调研阶段参考：`references/post-pmalone-top30.md`（已抓取的歌手 Top 30 排行榜，可直接作为二创曲目来源）

## 输出结构

```
输出文件夹/
├── 01_二创歌名.wav             # AI音乐音频（最终交付格式）
├── 01_二创歌名.txt             # 纯歌词文本
├── 01_二创歌名_cover.jpg       # 歌曲封面图
├── 02_二创歌名.wav
├── 02_二创歌名.txt
├── 02_二创歌名_cover.jpg
...（共 N 首）
└── {原Excel文件名}_完整包.xlsx # 含所有信息的最终Excel
```

**音频格式要求**：最终交付 WAV（44.1kHz / 16bit / Stereo）。原生 `.m4a` 转换为 WAV 后**立即删除 M4A 原文件**，不保留双份。

**ffmpeg 转换命令（转换后自动删 M4A）：**
```bash
cd /path/to/output
for f in *.m4a; do
  ffmpeg -i "$f" -acodec pcm_s16le -ar 44100 -ac 2 "${f%.m4a}.wav" && rm "$f"
done
```

## 执行原则

1. **先调研后制作**：第一步永远是确定二创曲目列表——搜索歌手热门歌曲排行榜（多平台：QQ音乐/网易云/酷狗/微博/百度），按热度排序，生成完整歌曲列表 Excel，确认后再进入音乐生成流程。**不做调研直接开始是错误顺序。**
2. **质量审查优先于生成**：用户明确要求"先检查生成的有有没有问题"时，先对已有内容（markdown/Excel）做质量审查，发现问题修完再继续。**不要跳过审查直接进入下一步。**
3. **歌词内容：优先直接 LLM 生成，API 调用备选**：
   - **直接生成**（推荐）：用 LLM 能力直接写 35 首的完整歌词和 prompt，写入 markdown 文件。此方法稳定、可控、不受 API RPM 限制。本session（Post Malone 35首）即用此方法成功。
   - **API 调用**（备选）：仅当用户要求"用 API 生成"或内容已存储在 Excel 中时，才调用 MiniMax API。API 调用受 300s 超时限制，批量调用（7首以上）极易超时。
4. **顺序执行**：调研 → 质量审查 → 内容生成（LLM/手动写） → 歌词TXT导出 → 音乐生成 → 封面图，三步串行
5. **错误不中断**：单首失败不影响其他歌曲，记录错误并继续
6. **幂等命名**：文件名含序号，不覆盖同一文件夹内其他文件
7. **不暴露AI痕迹**：最终包不添加任何"AIGC辅助"等标识

## 调研阶段：中歌手歌曲列表制作（关键步骤）

当用户要求为某歌手制作"热门歌曲及二次创作.xlsx"时，执行以下步骤：

### Step 1：读取源文件结构

读取同赛事已完成的任意歌手 Excel（如 `薛之谦_热门歌曲及二次创作.xlsx`），确认：
- Sheet 1 命名格式：`{歌手名}热门歌曲`
- 列结构：`排名 | 歌名 | 发行年份 | 热度指标 | 平台`
- Sheet 2 命名格式：`二次创作-{歌名}({二创主题})`
- Sheet 2 内容：`prompt` + `lyrics` 两个字段

### Step 2：搜索目标歌手完整歌曲列表

搜索关键词：`{歌手名} 热门歌曲 排行` + `{歌手名} 全部歌曲 专辑列表`

从搜索结果中提取：
- **成名曲/冠军曲**：播放量/评论量数据（"破亿"、"霸榜20周"等）
- **专辑全曲目**：从专辑介绍里抓取（如"《平凡的一天》12首全原创"）
- **OST/影视曲**：注明来源（如"《雄狮少年》主题曲"）
- **平台热度**：网易云/QQ音乐/酷狗各平台的排名表现

**中国歌手热门歌曲参考搜索结果字段**：

| 字段 | 示例 |
|------|------|
| 播放量 | "24小时破千万、首周破亿"、"酷狗首支破亿单曲" |
| 榜单表现 | "霸榜20周"、"网易云热歌榜常驻" |
| 专辑收录 | "《小王》专辑收录11首"、"连续5周蝉联全球总榜冠军" |
| 评论数 | "评论突破10万"、"网易云评论10万+" |
| 奖项/认证 | "东方风云榜十大金曲"、"咪咕汇年度十大金曲" |

### Step 3：数量确认

用户说"35首"——**立刻确认数量**，不在未确认前就开始做。如果用户没说具体数量，默认做满表格能容纳的数量（如10首/35首）。

### Step 4：生成 Excel

**Sheet 1 歌曲列表**（按热度降序排列）：

```python
songs = [
    (1, "歌名", 年份, "热度指标", "平台/专辑"),
    (2, "歌名", 年份, "热度指标", "平台/专辑"),
    # ... 共 N 首
]
```

**Sheet 2 二创 prompt 模板**（英文，自然人类写作风格，不过度堆砌形容词）：

```text
Chinese Pop Ballad, emotional and restrained, inspired by {歌手名}'s melancholic storytelling style with a shift toward acceptance. Male vocals, slightly hoarse and warm, late 20s to early 30s timbre, carrying the weight of letting go yet finding peace. Acoustic guitar driven with subtle piano accents, light synth strings for emotional depth. Soft kick and delicate hi-hat pattern, no heavy percussion. Melancholic yet calming — the pain of missed love transformed into quiet release (释怀). Bittersweet, like saying goodbye to someone you still think about. 70-80 BPM.
```

**Sheet 2 歌词模板**（中文，[Verse] [Pre-Chorus] [Chorus] [Verse 2] [Bridge] [Outro] 结构）：

```text
[Verse 1]
（4行，每行6-10字，自然叙事）
[Pre-Chorus]
（2行，过渡情绪）
[Chorus]
（4-6行，主题句重复）
[Verse 2]
（4行，故事延续）
[Pre-Chorus]
（2行，情绪递进）
[Chorus]
（重复或变奏）
[Bridge]
（2-4行，全曲情感高点）
[Outro]
（1-2行，留白收尾）
```

### Step 5：保存路径

用户会指定保存路径（注意：桌面路径含空格需加引号）。默认路径格式：
```
/Users/rosess/Desktop/AI 音乐比赛 20-50/{歌手名}二创/{歌手名}_热门歌曲及二次创作.xlsx
```

### 已知歌手歌曲数据（可直接复用）

> ⚠️ 以下数据来自 2025 年 5 月 7 日搜索结果，供参考

**毛不易 35 首热门歌曲**（按热度排序）：见 `references/mao-buyi-top35.md`

**薛之谦 Top 10**（源文件，已核实）：
消愁/像我这样的人/平凡的一天/不染/牧马城市/盛夏/借/无问/一荤一素/无名的人（附完整热度数据）

## API Key 配置（必须从 auth.json 读取，禁止硬编码）

```python
import json
with open('/Users/rosess/.hermes/auth.json') as f:
    d = json.load(f)
API_KEY = d['credential_pool']['minimax-cn'][0]['access_token']
BASE_URL = 'https://api.minimaxi.com/v1'
```

**注意**：
- `.env` 文件里的 key 是占位符（`***`），沙盒 `execute_code` 读不到真实值
- 必须从 `~/.hermes/auth.json` 的 `credential_pool['minimax-cn']` 读取有效 key
- `minimax-cn` 是国内版 key（有效）；`minimax` 国际版 key 返回 401

## 已知陷阱（踩过必记）

### ① Billboard 图表数据抓取——Wikipedia wikitext 解析

当从 Wikipedia discography 页面抓取单曲排名时，wikitext 表格的结构如下（以 Post Malone 为例）：

```
! scope="row"| "[[White Iverson]]"
| rowspan="2"| 2015
| 14 || — || 41 || — || 91 || — || — || — || — || 117
|
* RIAA: Diamond
| rowspan="5"| ''Stoney''
```

**正确解析步骤：**

1. 用 Wikipedia API `action=parse&prop=wikitext&section=N` 获取原始 wikitext
2. `re.split(r'\n\|-\n', wikitext)` 分行
3. 找 chart line：`for ln in row.split('\n'): if re.search(r'\|\s*\d+\s*\|\|', ln): chart_line = ln`
4. 清理：`cleaned = clean_text(chart_line).lstrip('|').strip()`（注意：`lstrip('|')` 去掉开头残留的 `|`，用 strip 不够）
5. 切 cell：`cells = re.split(r'\|\|', cleaned)`（10 个 chart 列：US, AUS, CAN, DEN, IRE, NLD, NOR, NZ, SWE, UK）
6. 提取峰值：对每个 cell 执行 `re.search(r'(\d+)', cell_s)`（cell 内可能含 `| 8` 这样带管道的原始内容）

**常见 bug：**
- `cell.strip()` 后仍然带 `|` → 改用 `lstrip('|').strip()` 清理整行
- `re.search(r'^(\d+)$', cell)` 严格要求行首 → 改用 `re.search(r'(\d+)', cell_s)` 找任意位置的数字
- cell[0] 是 `'| 8'`（含管道）被 skip list 误判 → 改用 cell strip 后的内容做 skip 检查

### ② 下载音频时的 SSL 证书错误
MiniMax 返回的 audio_url 是 HTTPS，直接用 `urllib.request.urlopen` 会报：
`ssl.SSLCertVerificationError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed`

**必须这样修复**：
```python
import ssl
ctx = ssl._create_unverified_context()
req = urllib.request.Request(audio_url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=120, context=ctx) as r:
    audio_data = r.read()
```

### ② JSON 解析失败（thinking 标签嵌套）
MiniMax API 的 `resp.json()` 内部嵌了 `<thinking>...</thinking>` 标签，导致解析失败或结果不完整。**如果 JSON 解析正常但内容为空**，手动 strip：
```python
text = resp.text
import re
text = re.sub(r'<thinking>.*?</thinking>', '', text, flags=re.DOTALL).strip()
text = re.sub(r'<[/]?thinking[^>]*>', '', text).strip()
result = json.loads(text)
```

### ③ 已生成文件检测的 lstrip bug
文件名格式 `01_夏日心悸.m4a`，取 `f.split('_')[0]` 得 `"01"`。**禁止**用 `.lstrip('0')` 转成 `"1"` 再比较——这样"01"会变成空字符串。正确做法：
```python
num_str = f.split('_')[0]  # "01"
existing.add(num_str)      # 直接存字符串本身
# 比较时：if f"{song['num']:02d}" not in existing
```

### ④ 歌词质量审查清单（生成后必做）

每批歌词生成后，必须运行以下检查：

```python
import re

def review_lyrics_quality(markdown_content: str) -> list:
    """返回问题列表，空列表=通过"""
    issues = []
    song_blocks = re.findall(r'(## (\d+) - [^\n]+\n.*?)(?=## \d\d - |\Z)',
                              markdown_content, re.DOTALL)
    for song_match, num in song_blocks:
        lyrics_m = re.search(r'### 歌词\n\n```\n(.*?)```', song_match, re.DOTALL)
        if not lyrics_m:
            issues.append(f"{num}: 歌词块未找到")
            continue
        lyrics = lyrics_m.group(1)
        clean = re.sub(r'\[([^\]]+)\]', '', lyrics)
        chars = len(clean.replace('\n', '').replace(' ', ''))
        lines = [l for l in clean.split('\n') if l.strip()]
        en_chars = len(re.findall(r'[a-zA-Z]', clean))
        zh_chars = len(re.findall(r'[\u4e00-\u9fff]', clean))
        total = en_chars + zh_chars
        en_ratio = en_chars / total * 100 if total > 0 else 0

        if chars < 200:
            issues.append(f"{num}: 歌词{chars}字过短(<200)")
        if en_ratio > 5:
            issues.append(f"{num}: 英文占比{en_ratio:.1f}%过高")
        if '...' in lyrics or 'lines' in lyrics.lower():
            issues.append(f"{num}: 含占位符")
        # Prompt 质量检查
        prompt_m = re.search(r'### 曲风 Prompt.*?\n\n```\n(.*?)```',
                             song_match, re.DOTALL)
        if prompt_m:
            prompt = prompt_m.group(1)
            if not re.search(r'\d+\s*BPM', prompt, re.I):
                issues.append(f"{num}: Prompt缺BPM")
            if not re.search(r'(guitar|piano|bass|drums|synth|808|pad|string|fiddle)',
                             prompt, re.I):
                issues.append(f"{num}: Prompt缺具体instrument")
    return issues
```

**通过标准：**
- 35首歌全部到位，无缺失序号
- 每首歌含 [Verse] [Pre-Chorus] [Chorus]
- 歌词 200~1200 字，英文占比 < 5%
- Prompt 含 BPM + genre + mood + 至少一个具体乐器
- AI 写作特征（"本案例""数据截止"等）在元数据（标题/说明）中不存在

**本 session 实测结果（Post Malone 35首）：**
- 34/35 首歌词 200+ 字，1首（Motley Crew）194字边界值
- 英文占比平均 0.3%，几乎为零
- AI 特征：0 处（元数据）
- Prompt 问题：2处（缺 instrument / BPM 误报）
- 总览 sheet 名为 `总览`，不是 `总览-10首二创`，需动态判断
- prompt 在 `A3` 单元格，歌词从第 5 行起逐行读取

## 歌词生成最佳实践（血的教训）

> ⚠️ **Taylor Swift 60首项目踩坑记录（2025-05-06）**
> 12/60首歌词质量差（占位符/截断），根因在生成环节，非后处理问题。

### 错误做法（gen_taylor2.py 的问题）

```python
# ❌ 错误1: temperature=1.0 结构化JSON输出
temperature=1.0  # 模型在创意模式下输出占位符 "..." 而非真实歌词

# ❌ 错误2: BATCH_SIZE=5 批量生成
BATCH_SIZE = 5  # 5首歌 × 400+字歌词 = 输出过长被截断或后半部分质量断崖

# ❌ 错误3: 无质量验证
data = extract_songs(raw)  # 解析完直接用，不检查歌词质量
all_results[num] = item    # 把占位符歌词也写入Excel
```

### 正确做法

**① 逐首生成（严禁批量）**

```python
# ✅ 正确: 一次只生成一首歌的歌词
for song in SONGS:
    prompt = build_lyrics_prompt(song)
    result = call_minimax(prompt)  # 单曲重试3次
    lyrics = parse_and_validate(result)  # 关键: 验证后才接受
    if not is_valid_lyrics(lyrics):
        retry_or_warn(song, lyrics)  # 质量不达标则重试或报警
```

**② 结构化JSON用低temperature (0.5~0.7)**

```python
# ✅ 正确: JSON结构用低温，歌词内容再单独处理
resp = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": prompt}],
    max_tokens=8192,
    temperature=0.6,  # ✅ 生成JSON结构时低温更稳定
    extra_body={"reasoning_split": False}
)
```

**③ 必须验证歌词质量（4条硬规则）**

```python
def is_valid_lyrics(lyrics: str) -> bool:
    """歌词质量验证 - 4条全通过才接受"""
    if not lyrics or len(lyrics) < 80:          # ① 长度不够
        return False
    if '...' in lyrics or 'lines' in lyrics:    # ② 含占位符
        return False
    if lyrics.count('\n') < 10:                  # ③ 行数太少
        return False
    # ④ 必须是真实中文（不含3个以上连续英文单词）
    import re
    if re.search(r'[a-zA-Z]{4,}', lyrics):       # ④ 英文过多
        return False
    return True
```

**④ 单曲失败立即重试（最多3次），不堆积**

```python
for attempt in range(3):
    raw = call_minimax(prompt)
    lyrics = extract_lyrics(raw)
    if is_valid_lyrics(lyrics):
        break
    print(f"  ⚠️ Song {num} attempt {attempt+1} failed quality check, retrying...")
else:
    print(f"  ❌ Song {num} failed after 3 attempts - marking for manual review")
    # 不静默跳过，记录下来
```

### 为什么批量生成歌词会失败？

5首歌同时生成时，模型需要维持5套独立的JSON结构 + 5段中文歌词，输出极易：
- 超过 max_tokens → 被截断 → 后半截歌曲歌词不完整
- 模型在第3-5首歌"走神" → 输出占位符
- 结构混淆 → extract_songs() 解析到损坏的JSON对象

**结论：歌词生成必须逐首，贪快必出问题。**

### ⑤ 二创歌名查重规则（生成后必做）

**生成二创歌名后，必须运行以下检查，有问题当场修改：**

```python
import re

def review_song_names(songs: list) -> list:
    """songs: [{'num': '01', 'title': '荣华尽头', 'orig': 'Rockstar'}, ...]
       返回问题列表，空列表=通过"""
    issues = []

    for s in songs:
        t = s['title']
        o = s['orig'].split('（')[0].strip()  # 去括号

        # ① 完全相同 → 强制修改
        if t == o:
            issues.append(f"{s['num']}: 二创名'{t}'与原曲名完全相同，必须修改")

        # ② 二创名太短（≤2字）→ 建议加长
        if len(t) <= 2 and t != o:
            issues.append(f"{s['num']}: 二创名'{t}'过短（{len(t)}字），建议加长避免混淆")

    # ③ 二创歌名互相重复（整体查一次，不重复报错）
    title_to_nums = {}
    for s in songs:
        title_to_nums.setdefault(s['title'], []).append(s['num'])
    for t2, nums in title_to_nums.items():
        if len(nums) > 1:
            issues.append(f"二创名'{t2}'重复于: {', '.join(nums)}")

    return issues
```

**硬规则：**
- 二创歌名 **严禁** 与原曲名完全相同（零容忍）
- 二创歌名 ≤2字时必须加长（如"两周"→"两周太久"，"疯"→"疯人梦"）
- 二创歌名之间不得完全重复
- 修改歌名后，同步重命名所有对应文件（.m4a / .wav / .txt / _cover.jpg）

**修改后同步重命名文件示例：**
```python
import os, glob

OUT_DIR = '/path/to/output'
old_prefix = '02_疯'
new_prefix = '02_疯人梦'
for ext in ['.m4a', '.wav', '_cover.jpg', '.txt']:
    for f in glob.glob(os.path.join(OUT_DIR, f'{old_prefix}{ext}')):
        new_path = f.replace(old_prefix, new_prefix, 1)
        os.rename(f, new_path)
        print(f'  ✅ {os.path.basename(f)} → {os.path.basename(new_path)}')
```

---

## 代码执行模板

### 模板A: 歌词生成（逐首 + 验证）

```python
#!/usr/local/bin/python3
"""Generate lyrics - 逐首 + 质量验证版"""
import openai, json, re, time

# 从 auth.json 读取 API Key
with open('/Users/rosess/.hermes/auth.json') as f:
    d = json.load(f)
API_KEY = d['credential_pool']['minimax-cn'][0]['access_token']
BASE_URL = 'https://api.minimaxi.com/v1'
MODEL = "MiniMax-M2.7-highspeed"

SONGS = [
    (1, "Cruel Summer", "Lover", 2019, "夏日的暗恋与心跳"),
    # (num, 原曲名, 专辑, 年份, 二创主题)
]

def strip_thinking(text):
    text = re.sub(r'<thinking>[\s\S]*?</thinking>', '', text)
    text = re.sub(r'</?think[^>]*>', '', text)
    return text.strip()

def is_valid_lyrics(lyrics: str) -> bool:
    """4条验证全通过才接受"""
    if not lyrics or len(lyrics) < 80:
        return False
    if '...' in lyrics or 'lines' in lyrics.lower():
        return False
    if lyrics.count('\n') < 10:
        return False
    if re.search(r'\b[a-zA-Z]{4,}\b', lyrics):  # 连续4+字母 = 英文占位符
        return False
    return True

def build_prompt(num, orig_name, album, year, theme):
    return f"""为Taylor Swift的歌曲《{orig_name}》创作中文二创歌词。

要求:
- 中文歌词，自然人类写作风格
- 时长2-3分钟，结构: [Verse 1] [Pre-Chorus] [Chorus] [Verse 2] [Bridge] [Outro]
- 每段4-8行，每行6-12字
- 主题: {theme}
- 输出格式（严格JSON）:
{{"num":{num},"title":"2-5字中文歌名","prompt":"English Suno music prompt","lyrics":"歌词内容带结构标签"}}

仅输出JSON，不解释。"""

def call_and_validate(num, orig_name, album, year, theme):
    prompt = build_prompt(num, orig_name, album, year, theme)
    client = openai.OpenAI(api_key=API_KEY, base_url=BASE_URL)

    for attempt in range(3):
        try:
            resp = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=4096,
                temperature=0.6,  # ✅ JSON结构用低温
                extra_body={"reasoning_split": False}
            )
            raw = resp.choices[0].message.content
            text = strip_thinking(raw)

            # 尝试解析JSON
            try:
                obj = json.loads(text)
            except:
                # 尝试从混合文本中提取JSON
                m = re.search(r'\{[\s\S]*\}', text)
                if m:
                    obj = json.loads(m.group())
                else:
                    print(f"  ❌ Song {num} attempt {attempt+1}: JSON解析失败")
                    continue

            lyrics = obj.get('lyrics', '')
            if not is_valid_lyrics(lyrics):
                print(f"  ⚠️ Song {num} attempt {attempt+1}: 质量不达标 ({len(lyrics)}字, {lyrics[:30]!r})")
                time.sleep(2)
                continue

            print(f"  ✅ Song {num}: {obj.get('title','N/A')} ({len(lyrics)}字)")
            return obj
        except Exception as e:
            print(f"  ❌ Song {num} attempt {attempt+1}: {e}")
            time.sleep(3)

    return None  # 3次全失败

all_results = {}
for num, orig, album, year, theme in SONGS:
    print(f"Processing {num}: {orig}")
    result = call_and_validate(num, orig, album, year, theme)
    if result:
        all_results[num] = result
    time.sleep(1)

# 保存
with open('/tmp/lyrics_results.json', 'w', encoding='utf-8') as f:
    json.dump(all_results, f, ensure_ascii=False, indent=2)
print(f"\n完成: {len(all_results)}/{len(SONGS)}")

failed = [n for n, *_, in SONGS if n not in all_results]
if failed:
    print(f"失败列表: {failed}")
```

### 模板B: 音乐生成 + 歌词TXT + 封面图（完整流水线）

```python
#!/usr/local/bin/python3
"""Music pipeline - 完整版（复用上面的歌词结果）"""
import openpyxl, requests, urllib.request, os, time, json, ssl, re
from PIL import Image

# API Key
with open('/Users/rosess/.hermes/auth.json') as f:
    d = json.load(f)
API_KEY = d['credential_pool']['minimax-cn'][0]['access_token']
BASE_URL = 'https://api.minimaxi.com/v1'
OUT_DIR = "/path/to/output"
os.makedirs(OUT_DIR, exist_ok=True)
ctx = ssl._create_unverified_context()  # ✅ SSL修复

def export_lyrics_to_txt(song_num, title, lyrics, out_dir):
    """歌词 → TXT（去掉结构标签）"""
    # 移除 [Verse] [Chorus] 等标签
    clean = re.sub(r'\[([^\]]+)\]', '', lyrics)
    lines = [l.strip() for l in clean.split('\n') if l.strip()]
    safe_title = title.replace('/', '_').replace('\\', '_')
    out_path = os.path.join(out_dir, f"{song_num:02d}_{safe_title}_lyrics.txt")
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    return out_path

def generate_cover(title, theme, out_dir, song_num):
    """生成封面图 + 超分到4K"""
    theme_map = {
        "释然": "warm golden hour, silhouette walking, open road, hopeful cinematic",
        "心痛": "rainy window, single figure, blue tones, melancholic, cinematic",
        "甜蜜": "pink twilight, two silhouettes, romantic, soft bokeh, tender",
        "复仇": "dark crimson, dramatic lighting, fierce woman, power, cinematic",
        # ... 按需扩展
    }
    keyword = next((v for k, v in theme_map.items() if k in theme), theme)
    prompt = f"{keyword}, album cover, music single, high quality, photorealistic, 4K, 1:1"

    # 生成 (image-01, RPM=10, 间隔≥7秒)
    img_resp = requests.post(
        f"{BASE_URL}/image_generation",
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={"model": "image-01", "prompt": prompt, "response_format": "base64", "aspect_ratio": "1:1"},
        timeout=60
    )
    img_data = json.loads(img_resp.text)
    img_b64 = img_data['data'][0]

    # 保存原图
    import base64
    safe_title = title.replace('/', '_').replace('\\', '_')
    out_path = os.path.join(out_dir, f"{song_num:02d}_{safe_title}_cover.jpg")
    with open(out_path, 'wb') as f:
        f.write(base64.b64decode(img_b64))

    # 超分到3840x3840 (4K)
    with Image.open(out_path) as img:
        big = img.resize((3840, 3840), Image.LANCZOS)
        big.save(out_path, 'JPEG', quality=95)
    print(f"  封面 ✅ {out_path} (4K)")
    return out_path

def generate_music(song_num, title, prompt_text, lyrics):
    """生成AI音乐 + 下载（线程安全）"""
    payload = {
        "model": "music-2.6",
        "prompt": prompt_text,
        "lyrics": lyrics,
        "output_format": "url",
        "is_instrumental": False,
        "aigc_watermark": False
    }
    resp = requests.post(
        f"{BASE_URL}/music_generation",
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        json=payload,
        timeout=240
    )
    # thinking 标签可能跨多行，必须 DOTALL
    raw = re.sub(r'<thinking>[\s\S]*?</thinking>', '', resp.text, flags=re.DOTALL)
    raw = re.sub(r'</?think[^>]*>', '', raw).strip()
    result = json.loads(raw)

    if result.get("base_resp", {}).get("status_code") != 0:
        raise Exception(f"API failed: {result}")

    audio_url = result["data"]["audio"]
    duration_ms = result.get("extra_info", {}).get("music_duration", 0)
    safe_title = title.replace('/', '_').replace('\\', '_').replace(' ', '')
    out_path = os.path.join(OUT_DIR, f"{song_num:02d}_{safe_title}.m4a")

    req = urllib.request.Request(audio_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120, context=ctx) as r:
        with open(out_path, "wb") as f:
            f.write(r.read())

    size = os.path.getsize(out_path)
    print(f"  ✅ {song_num:02d} {title} | {duration_ms/1000:.0f}s | {size/1024/1024:.1f}MB")
    return out_path

def run_full_pipeline_concurrent(songs_data, out_dir, concurrency=10, submit_interval=2):
    """
    并发生成AI音乐主函数。
    songs_data: list of dict, each with keys: num(num_s), title, prompt, lyrics
    concurrency: 并发数，默认10（MiniMax付费用户20并发，10安全）
    submit_interval: 提交间隔秒数，默认2
    """
    results = {}
    errors = {}

    def worker(item):
        num_s = item['num']
        try:
            path = generate_music(num_s, item['title'], item['prompt'], item['lyrics'])
            results[num_s] = path
        except Exception as e:
            errors[num_s] = str(e)
            print(f"  ❌ {num_s} {item['title']}: {e}")

    threads = []
    for item in songs_data:
        t = threading.Thread(target=worker, args=(item,))
        t.start()
        threads.append(t)
        time.sleep(submit_interval)   # 提交间隔

    for t in threads:
        t.join()

    print(f"\n完成! 成功:{len(results)} 失败:{len(errors)}")
    if errors:
        for num, err in errors.items():
            print(f"  ❌ {num}: {err}")
    return results, errors

def run_full_pipeline(lyrics_json_path, out_dir):
    """旧版顺序执行（保留兼容，建议用 run_full_pipeline_concurrent）"""
    with open(lyrics_json_path, encoding='utf-8') as f:
        songs = json.load(f)

    for num_str, info in songs.items():
        num = int(num_str)
        title = info['title']
        prompt_text = info['prompt']
        lyrics = info['lyrics']
        theme = info.get('theme', '')

        try:
            generate_music(f"{num:02d}", title, prompt_text, lyrics)
        except Exception as e:
            print(f"  ❌ 音乐失败: {e}")

        try:
            export_lyrics_to_txt(f"{num:02d}", title, lyrics, out_dir)
        except Exception as e:
            print(f"  ❌ 歌词导出失败: {e}")

        try:
            generate_cover(title, theme, out_dir, f"{num:02d}")
            time.sleep(8)  # image RPM=10, ≥7秒间隔
        except Exception as e:
            print(f"  ❌ 封面失败: {e}")

    print("✅ 全部完成！")
```

---

## 问题排查清单

| 现象 | 原因 | 解决方案 |
|------|------|---------|
| 歌词全是 `"..."` 占位符 | temperature太高(1.0)+批量生成 | 逐首+temperature=0.6 |
| 歌词只有3-4行就截断 | 输出被max_tokens截断 | 降低batch，减少同时生成歌曲数 |
| JSON解析失败 | thinking标签嵌套+模型输出乱码 | strip thinking后再解析 |
| 封面图是灰黑色 | prompt描述不清晰/主题词不在映射表里 | 扩展theme_map或手动构造prompt |
| 音乐生成失败(status_code!=0) | 歌词含敏感词/歌词太长/模型过载 | 检查歌词、缩短、重试 |
