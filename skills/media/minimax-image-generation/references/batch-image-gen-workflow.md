# MiniMax 批量图片生成 — 参考手册

## 本次 Session 关键产出

### 毛不易二创项目（35首）

**输出目录结构：**
```
毛不易二创/
├── 音乐MP3/          ← 35个 m4a
├── 封面图/           ← 35个 jpg（4K, LANCZOS超分）
├── 歌词TXT/          ← 35个 txt
├── 毛不易二创prompt歌词.md   ← prompt + 歌词
└── batch_gen_covers.py      ← 封面批量生成脚本
```

**文件命名规范（已加后缀防重名）：**
- 原来：`01_消愁.m4a / 01_消愁.jpg / 01_消愁.txt`
- 现在：`01_消愁·留白.m4a / 01_消愁·留白.jpg / 01_消愁·留白.txt`
- 规则：编号 + 歌名 + 创意后缀（留白/远山/夜航/浮生...），三端完全对齐

**后缀列表（35首）：**
留白、远山、夜航、浮生、尘梦、孤途、灯火、旧巷、微光、拾遗、候鸟、流年、故里、浅唱、低吟、烟火、如寄、回响、长街、站台、纸船、落款、无名、山丘、角落、独白、摆渡、黄昏、深蓝、此刻、旅人、拥抱、纯粹、间隙、缘由

---

## 批量重命名三端同步（关键流程）

当需要同时重命名三个目录（音乐/封面/歌词）时：

```python
import os

music_dir = "/path/音乐MP3"
cover_dir = "/path/封面图"
lyric_dir = "/path/歌词TXT"

# 第一步：只改歌词文件名，从结果提取新名
lyric_map = {}  # {编号: 新完整名}
for f in os.listdir(lyric_dir):
    if f.endswith('.txt'):
        num = f.split('_')[0]
        lyric_map[num] = f.replace('.txt', '')  # 包含后缀的新名

# 第二步：用歌词新名同步改音乐（编号不变，新名从歌词来）
for f in os.listdir(music_dir):
    if not f.endswith('.m4a'): continue
    num = f.split('_')[0]
    if num in lyric_map:
        new_name = f"{num}_{lyric_map[num]}.m4a"
        os.rename(os.path.join(music_dir, f), os.path.join(music_dir, new_name))

# 第三步：用歌词新名同步改封面
for f in os.listdir(cover_dir):
    if not f.endswith('.jpg'): continue
    num = f.split('_')[0]
    if num in lyric_map:
        new_name = f"{num}_{lyric_map[num]}.jpg"
        os.rename(os.path.join(cover_dir, f), os.path.join(cover_dir, new_name))

# 第四步：验证三端对齐
for i in range(1, 36):
    num = f"{i:02d}"
    m = [x for x in os.listdir(music_dir) if x.startswith(num+'_')]
    c = [x for x in os.listdir(cover_dir) if x.startswith(num+'_')]
    l = [x for x in os.listdir(lyric_dir) if x.startswith(num+'_')]
    assert m and c and l
    base = m[0].rsplit('.',1)[0]
    assert c[0].rsplit('.',1)[0] == base and l[0].rsplit('.',1)[0] == base
print("三端对齐验证: 35/35 ✅")
```

**易错点：不要基于旧音乐/封面文件名构建新名**（会导致双编号如 `01_01_消愁·留白.m4a`）。必须以歌词文件名为准源。

---

## 监控与调试

### 实时监控文件数增长
```bash
for i in 1 2 3 4 5 6 7 8 9 10; do
  count=$(ls "/path/封面图/" 2>/dev/null | wc -l)
  echo "$(date '+%H:%M:%S') - $count files"
  sleep 30
done
```

### 判断进程是否挂死
- 文件数停在 N（等于并发数）→ 信号量死锁，杀进程查 bug
- 文件数持续增长但慢 → 正常，只是速率低
- 进程消失、文件数不动 → API 报错，看 stderr

### 杀进程
```bash
# 找 PID
ps aux | grep batch_gen_covers | grep -v grep
# 杀
kill <PID>
```

---

## 封面 Prompt 设计规则

1. **禁止人脸**（默认）：剪影/逆光/远景/抽象/手部特写
2. **主题绑定**：每首歌的 prompt 根据歌词意境定制
3. **中英混用**：情感词英文，场景词中文
4. **无版权元素**：不引用电影/小说/真实地点名称

示例（消愁 → 酒光剪影）：
```
Cinematic close-up of a glowing lantern reflected on an old wooden table, 
配置 a glass of aged liquor, warm golden light, poetic and lonely atmosphere, 
shot from above, soft bokeh background, 4K photorealistic
```
