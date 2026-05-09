---
name: lyrics-txt
description: 根据歌曲名和歌词内容，生成纯TXT文件，每句歌词单独一行，格式与音乐播放器歌词（LRC）一致，无时间戳。触发词：生成歌词TXT、导出歌词TXT、歌词文本文件。
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [lyrics, txt, music, export]
---

# 歌词 TXT 导出技能

## 功能

将歌词内容导出为纯 TXT 文件，每句歌词单独一行，模拟音乐播放器无时间戳歌词格式（如 QQ 音乐、网易云音乐歌词面板）。

## 输入

- `song_name`: 歌曲名称（不含扩展名，将作为文件名）
- `lyrics`: 歌词内容（支持含结构标签如 `[Verse]` `[Chorus]` 的格式，导出时会移除标签只保留歌词正文）
- `output_dir`: 输出目录（默认 `~/Downloads`）

## 输出

在 `output_dir` 下生成 `{song_name}.txt`，内容示例：

```
那些深夜的酒 我早就不喝了
你的名字 也慢慢变淡了
感谢那几年 你曾陪我走过
教会我 如何好好爱自己呢

如果重来 我不会那么执着
有些人的出现 是为了让你成熟

其实我们都值得 被好好疼爱
错的人走了 对的人才会来
...
```

## 规则

1. 移除所有结构标签（`[Verse]` `[Pre-Chorus]` `[Chorus]` `[Bridge]` `[Intro]` `[Outro]` 等）
2. 空行保留（段落之间保留一个空行）
3. 纯文本，无任何附加信息（无歌名、无歌手名、无任何说明文字）
4. 编码：UTF-8

## 使用方式

调用 `execute_code` 直接运行以下模板：

```python
import os

def export_lyrics_txt(song_name, lyrics, output_dir="~/Downloads"):
    # 移除结构标签，保留歌词正文
    import re
    clean_lines = []
    for line in lyrics.strip().split("\n"):
        line = line.strip()
        if not line:
            clean_lines.append("")
        elif re.match(r"^\[.+\]$", line):
            continue  # 跳过标签行
        else:
            clean_lines.append(line)
    
    out_path = os.path.join(os.path.expanduser(output_dir), f"{song_name}.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(clean_lines))
    
    print(f"✅ 已导出: {out_path}")
    return out_path

# 示例调用
lyrics = """[Verse 1]
那些深夜的酒 我早就不喝了
你的名字 也慢慢变淡了

[Pre-Chorus]
如果重来 我不会那么执着

[Chorus]
其实我们都值得 被好好疼爱"""

export_lyrics_txt("歌曲名", lyrics, "~/Desktop")
```
