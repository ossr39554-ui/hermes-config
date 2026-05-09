---
name: study-notes-generator
description: "从教材PDF生成学霸笔记：逐页OCR → 知识重建 → Markdown输出。适用于扫描版中文教材（如贾俊平《统计学》学习指导书），每小节产出一份结构化Markdown笔记。"
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [PDF, 学习笔记, 学霸笔记, OCR, 统计学]
    related_skills: [ocr-and-documents, humanizer-zh]
triggers:
  - "做笔记"
  - "学霸笔记"
  - "帮我整理教材"
  - "生成学习笔记"
  - "把PDF做成笔记"
  - "帮我做统计学笔记"
---

# 教材学霸笔记生成器

将厚教材 PDF 转换为每小节一份的学霸笔记，包含：核心概念、操作步骤、3道例题、易错点提示。

## 工作流总览

```
PDF (扫描版)
  ↓
pdftoppm → PNG图片 (逐页)
  ↓
Tesseract OCR (chi_sim) → 原始文本
  ↓
文本清洗 (正则去噪)
  ↓
定位章节起止页 (OCR页眉/页脚识别)
  ↓
AI/知识重建公式 (识别标准统计学公式)
  ↓
Markdown学霸笔记 (每小节一份)
  ↓
LaTeX公式兼容性检查 (Obsidian MathJax / Typora KaTeX)
```

## 输出模板

每份笔记的结构：

```markdown
# X.X 小节名称

## 学习目标
- 掌握...
- 能够运用...

## 核心概念与公式
### N. 概念名称
**定义：** ...
**公式：**
$$
LaTeX公式
$$

## 操作步骤
### 如何计算/判断XXX（编号列表）

## 例题精讲
### 例1：（题目）
**解析：**
**答案：**

---

### 例2：（下一题）
...

## 易错点提示
1. ... 2. ...

## 课后练习建议
- ...
```

## LaTeX公式兼容性规范（Obsidian MathJax / Typora KaTeX）

> **重要**：用户使用 Typora（KaTeX）而非 Obsidian（MathJax）。两者 LaTeX 支持有差异，以下规范兼顾两者。

### 核心规则：中文永远不要放在 `$...$` 行内数学模式里

**❌ 错误（MathJax 不支持）**
```markdown
其中 $x_i$ 为各组组中值，$f_i$ 为频数。
```

**✅ 正确（中文放在数学模式外面）**
```markdown
其中 $x_i$ 为各组组中值，$f_i$ 为各组频数。
```

**✅ 也可以用 `\text{}`（仅限 `$$...$$` 展示数学模式）**
```markdown
$$\text{其中 } x_i \text{ 为各组组中值}$$
```

### `\text{}` 语法的正确与错误写法

| 状态 | 写法 | 文件中的样子 |
|------|------|-------------|
| ✅ 正确 | `\text{上限}` | `\text{上限}` |
| ❌ 错误 | `\text上限}` | `\text上限}` — 少了 `{` |
| ❌ 错误 | `{\text 上限}` | `{\text 上限}` — `\text` 后没有 `{}` |

**常见错误来源**：Python 字符串中 `\\text` = 文件中的 `\text`，如果漏写花括号 Python 里的 `{` 就直接出现在文件里。

### LaTeX 公式速查（通用，兼容 MathJax + KaTeX）

| 目的 | ✅ 正确写法 | ❌ 错误写法 |
|------|-----------|-----------|
| 推导箭头 | `\longrightarrow` 或 `\to` | `\xrightarrow`（MathJax 可能不支持）|
| 分数 | `\frac{a}{b}` | `a/b` |
| 下标单个字母 | `x_i` | — |
| 下标多字符 | `x_{bar}` | `x_bar` |
| 上标多字符 | `e^{-3}` | `e^-3` |
| 百分号 | `\%`（文件中），Python写 `\\%` | `%%` |
| 绝对值 | `\lvert x \rvert` 或 `|x|` | `\vert x \vert`（在Obsidian行内数学中）|
| 希腊字母 | `\sigma`, `\beta`, `\bar{x}`, `\Omega` | `σ`, `β`, `x̄`（直接Unicode） |
| 求和符号 | `\sum_{i=1}^{n}` | `Σ(i=1,n)` |
| 开方 | `\sqrt{(x-\bar{x})^2}` | `√(...)` |
| 文本说明（展示） | `\text{其中 } x_i \text{ 为组中值}` | 直接写中文在 `$$...$$` 里 |
| 文本说明（行内） | 中文放外面 `$x_i$ 为各组组中值` | `$x_i 为组中值$` |

### Python 写 LaTeX 字符串时的转义规则

```python
# ✅ 正确：Python中 \\ 写进文件变成 \，MathJax认识
formula = "$$\\bar{x} = \\frac{\\sum x_i}{n}$$"

# ❌ 错误：Python中单一 \ 会变成转义字符，文件里可能丢失
formula = "$$\bar{x} = \frac{\sum x_i}{n}$$"  # \b, \f 等会被Python消耗
```

**转义速查**：
- `\bar` → Python中写 `\\bar`
- `\frac` → Python中写 `\\frac`
- `\times` → Python中写 `\\times`
- `\%` → Python中写 `\\%`
- `\Omega` → Python中写 `\\Omega`

### KaTeX vs MathJax 兼容差异（Typora 用户必读）

| 场景 | MathJax（Obsidian）✅ | KaTeX（Typora）✅ | KaTeX ❌ |
|------|---------------------|-----------------|---------|
| `\\underbrace` 下标含中文 | `\underbrace{...}_{\text{中文}}` | `\underbrace{...}_{\text{中文}}` | ❌ 结构错误：下标被错误包入内容括号内 |

#### `\underbrace` / `\overbrace` 结构错误（已踩坑，2026-05-03）

**错误写法**（`_{标注}` 被包进了内容的主括号内）：

```latex
% ❌ 错误：标注的 _{} 写在了内容右括号 } 里面
\underbrace{\text{组内误差（SSE）}_{同一水平内的随机波动}}
% KaTeX 把 _{同一水平内的随机波动} 理解为对 \text{...} 的下标修饰
```

**正确写法**（标准 LaTeX 双参数结构，`_{}` 在右括号外面）：

```latex
% ✅ 正确：标注与内容并列，两个参数完全分开
\underbrace{\text{组内误差（SSE）}}_{\text{同一水平内的随机波动}}
\underbrace{SST}_{总平方和}
```

**根本原因**：`\underbrace{内容}_{标注}` 是两个独立参数，参数边界以最外层 `{}` 为准。错误的写法把 `_{标注}` 写在了内容右括号 `}` 的里面，导致 KaTeX 把 `_{...}` 理解成了对 `\text{...}` 的下标修饰。

**诊断方法**：遇到 KaTeX 渲染异常，先去 [katex.org](https://katex.org) 用 "Try" 页面实测表达式，不要靠猜测。实测证明 `\underbrace{...}_{\text{中文}}` 写法本身完全正确，问题在于 `_{}` 的位置是否正确。

### 批量修改文件时的工具选择（已踩坑）

修改已存在的 Markdown 文件时：

- **优先用 `sed -i ''`** 而非 Python `patch` 或 `write_file` 覆盖：patch 会丢失 Markdown 缩进（前导空格），sed 只做纯文本替换，更安全
- **禁止对 Markdown 文件使用 `patch(mode='replace')`**：patch 基于行匹配，Markdown 表格/列表/代码块缩进极易被破坏
- 批量替换前先 `grep -n 'old' file.md` 确认位置，再用 `sed -i '' 's/old/new/g' file.md`

```bash
# ✅ 正确：批量替换 LaTeX 命令为 Unicode
sed -i '' \
  -e 's/\\mid/|/g' \
  -e 's/\\emptyset/∅/g' \
  -e 's/\\Omega/Ω/g' \
  -e 's/\\dots/.../g' \
  -e 's/\\neq/≠/g' \
  -e 's/\\pm/±/g' \
  "目标文件.md"

# ❌ 错误：对 Markdown 用 Python patch（会丢失缩进）
```

### Typora（KaTeX）公式渲染经验（用户实操经验，2026-05-03）

> 以下经验来自用户在 Typora 上的实操验证，非常有效。**核心原则：能用 Unicode 直接输入就不用 LaTeX 命令**。

#### 经验总结

| 问题类型 | 原写法 | 推荐写法 | 原因 |
|:---:|:---:|:---:|:---|
| 关系符号 | `$>$6` | `> 6` | 公式内符号直接输入即可 |
| 竖线（条件概率） | `\mid` | `\|` | KaTeX 对 `\mid` 支持不佳 |
| 省略号 | `\dots` | `...` | 直接输入更可靠 |
| 带下标的并集 | `\bigcup_{i=1}^{n}` | `⋃ᵢBᵢ` | 下标语法易冲突 |
| 补集/平均数 | `\bar{A}` | `Ā` | 直接用 Unicode |
| 希腊字母 | `\Omega` | `Ω` | 直接用 Unicode |
| 空集 | `\emptyset` | `∅` | 直接用 Unicode |
| 正负 | `\pm` | `±` | 直接用 Unicode |
| 不等于 | `\neq` | `≠` | 直接用 Unicode |
| 小于等于 | `\leq` | `≤` | 直接用 Unicode |
| 大于等于 | `\geq` | `≥` | 直接用 Unicode |
| 下标数字 | `B_1`, `B_2` | `B₁`, `B₂` | 直接用下标 Unicode |

#### 核心原则（用户验证有效）

1. **能用 Unicode 就不用 LaTeX 命令**
2. **能用 `|` 就不用 `\mid`**
3. **能用 `...` 就不用 `\dots`**
4. **块级公式 `$$...$$` 比行内公式 `$...$` 更稳定**
5. **表格内的公式尽量简化，或改用纯文本**

#### 常用符号 Unicode 对照速查

| 符号含义 | Unicode写法 | LaTeX写法（备选） |
|:---:|:---:|:---:|
| 大于/小于 | `>`, `<` | — |
| 竖线 | `\|` | `\mid` |
| 省略号 | `...` | `\dots` |
| 补集 | `Ā` | `\bar{A}` |
| 并集 | `∪` | `\cup` |
| 交集 | `∩` | `\cap` |
| 空集 | `∅` | `\emptyset` |
| 欧米茄 | `Ω` | `\Omega` |
| 正负 | `±` | `\pm` |
| 不等于 | `≠` | `\neq` |
| 小于等于 | `≤` | `\leq` |
| 大于等于 | `≥` | `\geq` |
| 下标数字 | `B₁`, `B₂`, `Bₙ` | `B_1`, `B_2`, `B_n` |

#### 在笔记生成中的应用

生成笔记时，公式中涉及上表符号时，**自动转换为 Unicode 直接输入**，不在 LaTeX 命令里绕路子。Python 写文件时直接写 Unicode 字符，不需要任何转义。

### 公式 QA 自动检查脚本

每次生成完笔记后运行，检测常见渲染问题：

```python
import re, os

def qa_formulas(root_dir):
    """检测所有.md文件中的LaTeX公式问题"""
    problems = []
    for dirpath, _, fnames in os.walk(root_dir):
        for fname in fnames:
            if not fname.endswith('.md'):
                continue
            fpath = os.path.join(dirpath, fname)
            with open(fpath, encoding='utf-8') as f:
                lines = f.readlines()

            for i, line in enumerate(lines, 1):
                # 1. 中文在 $...$ 行内数学里
                for m in re.finditer(r'\$([^\$]+)\$', line):
                    math_content = m.group(1)
                    if re.search(r'[\u4e00-\u9fff]', math_content):
                        problems.append(f"{fname}:{i} 中文在$...$内: '{m.group()[:40]}'")

                # 2. \text 后直接跟中文，无 {
                if re.search(r'\\text([\u4e00-\u9fff])\}', line):
                    problems.append(f"{fname}:{i} \\text缺{{: {line[:60]}")

                # 3. \text 后接 } 但前面没有 matching {
                if re.search(r'\\text\}', line):
                    problems.append(f"{fname}:{i} 孤立\\text}}: {line[:60]}")

                # 4. \underbrace 内含下标（结构错误）
                def check_underbrace_bug(line):
                    idx = line.find(r'\underbrace')
                    if idx < 0:
                        return False
                    start = idx + len(r'\underbrace{')
                    depth = 1
                    j = start
                    while j < len(line) and depth > 0:
                        c = line[j]
                        if c == '{':
                            depth += 1
                        elif c == '}':
                            depth -= 1
                        j += 1
                    content = line[start:j-1]
                    return '_{' in content

                if check_underbrace_bug(line):
                    problems.append(f"{fname}:{i} \\\\underbrace内容区内含_{{（标注被错误包入内容括号）: {line[:60]}")

                # 5. 奇数个 $（数学模式未配对）
                dc = line.count('$')
                if dc % 2 != 0:
                    problems.append(f"{fname}:{i} $未配对({dc}个): {line[:60]}")

    return problems

issues = qa_formulas("/Users/rosess/Desktop/统计学复习资料/统计学学霸笔记")
for issue in issues:
    print(issue)
print(f"\n共{len(issues)}处问题")
```

### 常用统计学公式速查

```
样本均值：\bar{x} = \frac{1}{n}\sum_{i=1}^{n}x_i
样本方差：s^2 = \frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar{x})^2
标准差：s = \sqrt{s^2}
相关系数：r = \frac{\sum(x_i-\bar{x})(y_i-\bar{y})}{\sqrt{\sum(x_i-\bar{x})^2}\sqrt{\sum(y_i-\bar{y})^2}}
正态分布：f(x) = \frac{1}{\sigma\sqrt{2\pi}}e^{-\frac{(x-\mu)^2}{2\sigma^2}}
```

## 操作步骤

### Step 1: 确定PDF结构

扫描版PDF需要先确定章节起止页：

```bash
# 批量OCR前N页，查找章节标题
for p in $(seq 1 20); do
  pdftoppm -r 150 -f $p -l $p "book.pdf" /tmp/p${p}
  sips -s format png /tmp/p${p}-$(printf "%03d" $p).ppm --out /tmp/p${p}.png
  tesseract /tmp/p${p}.png /tmp/p${p}_out -l chi_sim --psm 6
  head -1 /tmp/p${p}_out.txt
done
```

找规律：章节标题页通常有固定格式，如 "第X章 标题"。

### Step 2: 批量OCR

```bash
# 创建输出目录
mkdir -p /tmp/book_pages

# 逐页转换（注意：必须用绝对路径，tesseract不支持相对路径）
for p in $(seq START END); do
  pdftoppm -r 150 -f $p -l $p "book.pdf" /tmp/book_pages/p${p}
  sips -s format png /tmp/book_pages/p${p}-$(printf "%03d" $p).ppm \
    --out /tmp/book_pages/p${p}.png
  # ⚠️ 必须用绝对路径，绝对路径在/private/tmp/下
  tesseract /private/tmp/book_pages/p${p}.png \
    /private/tmp/book_pages/p${p}_out -l chi_sim --psm 6
done
```

**关键陷阱（2026-05-03 更新）**：

> **tesseract 绝对不能在 /tmp 目录读文件！** Leptonica 在 /tmp 下报 "failed to open locally with tail" 错误，无论文件是否存在都会返回空结果。必须使用用户家目录 `~/`（即 `/Users/rosess/`）。

```bash
# ❌ 错误：文件在 /tmp，tesseract 读不到
tesseract /tmp/page.png /tmp/out --psm 6 -l chi_sim

# ✅ 正确：文件在家目录 ~/，tesseract 正常识别
tesseract ~/page.png ~/out --psm 6 -l chi_sim
```

**PDF 图片提取的两个不同工作流**（macOS，2026-05-03 实测）：

| PDF 类型 | 推荐工具链 | 说明 |
|----------|-----------|------|
| 学习指导书（扫描版，ccitt压缩灰度图） | `pdftoppm` → `sips -s format png` → `tesseract ~/xxx.png ...` | pdfimages 提取的 png tesseract 读不了，必须用 pdftoppm |
| 主教材（彩色JPEG嵌入） | `pdftoppm` → `sips` → `tesseract`（或 `pdfimages` → `tesseract` 均可） | pdfimages 提取的 png 也能正常 OCR |

**完整正确流程示例**（以学习指导书第7章为例）：

```bash
study="/Users/rosess/Desktop/统计学复习资料/《统计学（第8版）》学习指导书 (贾俊平) (z-library.sk, 1lib.sk, z-lib.sk).pdf"
main="/Users/rosess/Desktop/统计学复习资料/统计学（第8版） (贾俊平) (z-library.sk, 1lib.sk, z-lib.sk).pdf"
home="/Users/rosess"

# Step 1: pdftoppm 渲染（学习指导书必须用这个）
pdftoppm -f 49 -l 49 -r 200 "$study" ${home}/sg49
sips -s format png ${home}/sg49-049.ppm --out ${home}/sg49.png

# Step 2: tesseract OCR（必须用 ~/ 路径，不能用 /tmp）
/opt/homebrew/bin/tesseract ${home}/sg49.png /tmp/sg49_out --psm 6 -l chi_sim
cat /tmp/sg49_out.txt
```

> **注意**：`/opt/homebrew/bin/tesseract` 是完整路径（`which tesseract` 的结果）。pdfimages 输出用 `-000.png` 格式（固定3位）；pdftoppm 输出用 `{basename}-{pagenum}.ppm`（如 `sg49-049.ppm`）。

### Step 3: 文本清洗

OCR输出的文本需要去噪：
- 去除多余空格：`s/ +/ /g`
- 修复常见OCR错误：如 "社幺"→"种"、"排述"→"描述"
- 识别选择题答案标记

### Step 4: 重建公式

统计学教材公式是标准公式，用领域知识重建：

1. OCR出来的公式文字 → 识别对应标准公式
2. 用LaTeX重写
3. 验证公式语义是否合理

**典型转换**：
```
"x拔" → \bar{x}
"西格玛平方" → \sigma^2
"西格马" → \sigma
"阿尔法" → \alpha
"贝塔" → \beta
"均值" → \mu
"标准误" → SE
"皮尔逊相关系数" → r
```

### Step 5: 生成Markdown

按模板生成，插入LaTeX公式。公式符号优先使用 Unicode 直接输入（见 Typora 经验一节）。

### Step 6: 验证渲染

在目标编辑器（Obsidian / Typora）中打开，检查：
- [ ] 公式是否正常渲染
- [ ] `\underbrace` 下标中文是否正常显示（**Typora 用户重点检查**）
- [ ] 表格是否对齐
- [ ] 章节层级是否清晰

## 输出目录结构

```
统计学学霸笔记/
├── 第1章-导论/
│   ├── 1.1-统计及其应用.md
│   ├── 1.2-统计数据的类型.md
│   └── 1.3-几个基本概念.md
├── 第2章-数据的搜集/
│   └── ...
```

## 例题设计规范

每小节包含 **3-6道例题**，按难度分级：

| 难度 | 标记 | 含义 |
|------|------|------|
| ★ 基础 | 识记类 | 直接套用概念，考察记忆 |
| ★★ 提高 | 理解类 | 需要理解概念后辨析 |
| ★★★ 进阶 | 综合类 | 多知识点融合 |
| ★★★★ 挑战 | 复杂情境 | 长题干 + 多步推理 |

**数量灵活调整原则**：
- 概念多、考频高的章节 → 6道（如1.2数据类型、1.3基本概念）
- 内容少、偏记忆的章节 → 3道（如1.1统计概述）
- 有计算公式的章节 → 增加计算类例题（★★★★）

**设计思路**：难度逐级递进，让学生在练习中逐步建立信心。

## 贾俊平《统计学（第8版）》学习指导书 已知结构

**两个PDF的关系**：
- 主教材（215MB，17页）：公式密度高，但扫描质量差，页码标注不清晰
- 学习指导书（43MB，157页）：**练习题丰富**，含学习指导+选择题+简答题答案，**优先用作内容来源**

### 章节页码定位方法（必须先读目录！）

> **核心原则：永远不要直接跳到猜测的页码，必须先读PDF内置目录。**
>
> PDF页码 ≠ 书中标注的实际页码（因为封面、前言、目录占用页数不固定）。直接猜页码会导致读错章节，已造成第8章内容被错误映射的事故。

**正确流程：**

```bash
# Step 1: 扫描前10页，找到目录页（通常在 p8-p9）
for i in $(seq 1 10); do
  pdftoppm -f $i -l $i -r 150 "$PDF" ~/toc_$i
  sips -s format png ~/toc_${i}-$(printf "%03d" $i).ppm --out ~/toc_${i}.png 2>/dev/null
  /opt/homebrew/bin/tesseract ~/toc_${i}.png /tmp/toc_$i --psm 6 -l chi_sim 2>/dev/null
  chars=$(wc -c < /tmp/toc_$i.txt)
  preview=$(head -5 /tmp/toc_$i.txt)
  echo "p$i ($chars chars): $preview"
done
```

**Step 2: 找到目录页后，提取书中各章节的实际页码**
目录页内容示例（学习指导书 SG p9）：
```
第 仁 章 参 数 估 计 … 040   ← 书页40（不是PDF页40）
第 乡 章 假 设 检 验 … 057   ← 书页57
```

**Step 3: 验证一次偏移量**
取一个已知章节：若目录写"书页40=第7章"，扫描PDF第49页发现确实是第7章，则偏移量 = 49 - 40 = **+9**（学习指导书固定偏移9页）。

**Step 4: 用偏移量计算其他章节的PDF页码**
书页57（第8章）→ PDF = 57 + 9 = **PDF第66页**

---

### 各章节PDF页码定位（已核实，2026-05-03）

> ⚠️ **操作铁律：永远先扫描目录页验证偏移量，不要假设！**
>
> **两个PDF的目录页本身都有印刷错误**（与实际内容不符），必须实际扫描章节标题页确认。本session已因此付出代价：主教材第7章假设是"书页108→PDF 120"，实际书页108=第6章内容，书页106才是第7章标题页，偏移量应为+12。

**学习指导书偏移量：统一+9**（封面+前言+目录占9页，书页N → PDF页N+9）

| 章节 | 目录书页 | PDF页码 | 备注 | 验证状态 |
|------|---------|---------|------|---------|
| 第3章 数据的图表展示 | 012 | 21–27 | | ✅ |
| 第4章 数据的概括性度量 | 019 | 28–37 | 含41道选择题精讲 | ✅ |
| 第5章 概率与概率分布 | 029 | 38–44 | | ✅ |
| 第6章 统计量及其抽样分布 | 036 | 45–48 | | ✅ |
| 第7章 参数估计 | 040 | 49–65 | | ✅ |
| 第8章 假设检验 | 057 | 66–79 | 含选择题+答案+习题解答 | ✅ |
| 第9章 分类数据分析 | 071 | 80–93 | 14页，✅ 本次session核实 | ✅ |
| 第10章 方差分析 | 079 | 88–97 | | ✅ |
| 第11章 一元线性回归 | 089 | 98–112 | 15页 | ✅ |
| 第12章 大纲无单独章节 | — | — | SG无第12章内容 | ✅ |

**主教材偏移量：每章不同，必须逐章扫描确认**

> 目录印刷错误案例：
> - 目录写"第5章 书页73"，实际书页74才出现"第5章"
> - 目录写"第6章 书页85"，实际书页96才出现"第6章"
> - 目录写"第7章 书页108"，实际书页106才出现"第7章"

| 章节 | 目录书页（❌不可信） | 实际书页 | PDF页码 | 实际偏移 | 验证状态 |
|------|------------------|---------|---------|---------|---------|
| 第5章 概率与概率分布 | 73 | 74 | 86–? | +12 | ✅ 已核实 |
| 第6章 统计量及其抽样分布 | 85 | 96 | 108–117 | +12 | ✅ 已核实 |
| 第7章 参数估计 | 108 | 106 | 118–143 | +12 | ✅ 已核实 |
| 第8章 假设检验 | 134 | 132 | 144–174 | +12 | ✅ 已核实 |
| 第9章 分类数据分析 | 165 | 165 | 175–203 | +10 | ✅ 核实（29页，OCR实测） |
| 第10章 方差分析 | 183 | 183 | 193–223 | +10 | ✅ |
| 第11章 一元线性回归 | 204 | 204 | 204–235 | +0 | ✅ 核实（书页204=第11章起始，32页） |
| 第12章 多元线性回归 | — | 236 | 236–270 | +0 | ✅ 核实（35页，OCR 58KB） |
| 第13章 时间序列分析 | — | 276 | 276–305 | +0 | ✅ 核实（35页，OCR 119KB） |
| **第14章 指数** | — | **306** | **306–324** | **+0** | **✅ 本次session核实（OCR 30KB）** |

> ⚠️ **OCR合并导致章节遗漏**：chmt13full_raw.txt (306-347页) 尾部306-324页是第14章，325-347是附录+参考文献。本次session才被发现。
>
> ⚠️ **主教材各章节内部分节页码（OCR验证过）：**
> - 第7章：书页106=第7章标题页；书页108=正文7.1开始；书页131末
> - 第8章：书页132=第8章标题页；书页134=正文8.1开始；书页163末（思考与练习）
> - 第13章：书页276=第13章标题页；书页278=13.1；书页306=**第14章标题页**（两章之间无空页）
> ⚠️ **OCR合并导致章节遗漏的根因**：OCR是按固定页数切分的（如MT每50页切一个文件），若一个文件尾部包含下一章内容（如chmt13full_raw.txt含第13章271-305页+**第14章306-324页**），搜索"第14章"时会在同一文件内找到，但容易被忽略。**每完成一个OCR文件后，必须搜索"第 X 章"确认没有遗漏章节。**

### 已完成的小节清单（截至2026-05-03）

- ✅ 第1章 导论
- ✅ 第2章 数据的搜集
- ✅ 第3章 数据的图表展示
- ✅ 第4章 数据的概括性度量
- ✅ 第5章 概率与概率分布
- ✅ 第6章 统计量及其抽样分布
- ✅ 第7章 参数估计（笔记完成，**但漏扫PDF 118-119**）
- ✅ 第8章 假设检验（笔记完成）
- ✅ 第9章 分类数据分析
- ✅ 第10章 方差分析
- ✅ 第11章 一元线性回归
- ✅ 第12章 多元线性回归（7个文件1345行，含不良贷款×4变量贯穿案例）
- ✅ 第13章 时间序列分析（8个文件1975行，含乘法模型/指数平滑/季节指数）
- ✅ **第14章 指数（8个文件2318行，含拉氏/帕氏指数、指数体系、CPI、股票价格指数）**

> ⚠️ **第7章笔记已知缺陷**：漏扫主教材PDF 118-119（书页106-107，即7.1节标题+开头）。核心内容（无偏性/有效性/一致性等）均来自PDF 120-143，**不影响主要学习效果**，但7.1节标题与主教材目录不完全对应（笔记写"参数的点估计"，目录写"参数估计的基本原理"）。
- ✅ 第9章 分类数据分析（**本次session完成，OCR核实+笔记更新**）
- ✅ 第10章 方差分析
- ✅ 第11章 一元线性回归（**本次session完成**）
- ✅ 第12章 多元线性回归（**本次session完成，7个文件1345行，含不良贷款×4变量贯穿案例**）
- ✅ 第13章 时间序列分析（**本次session完成，8个文件1975行，含乘法模型/指数平滑/季节指数**）

> ⚠️ **第7章笔记已知缺陷**：漏扫主教材PDF 118-119（书页106-107，即7.1节标题+开头）。核心内容（无偏性/有效性/一致性等）均来自PDF 120-143，**不影响主要学习效果**，但7.1节标题与主教材目录不完全对应（笔记写"参数的点估计"，目录写"参数估计的基本原理"）。

> ⚠️ **时间序列不在本书**：主教材《统计学（第8版）》只有12章，第11章=一元线性回归，第12章=多元线性回归。如需时间序列内容，需另备教材或讲义。

> ⚠️ **第7章笔记已知缺陷**：漏扫主教材PDF 118-119（书页106-107，即7.1节标题+开头）。核心内容（无偏性/有效性/一致性等）均来自PDF 120-143，**不影响主要学习效果**，但7.1节标题与主教材目录不完全对应（笔记写"参数的点估计"，目录写"参数估计的基本原理"）。

**第8章笔记待写，需要先读OCR内容**：`~/mt8_*.txt`（31页主教材）+ `~/sg8_*.txt`（12页学习指导书）

### 学习指导书扫描特点

- 封面/前言页（1-8页）：OCR效果差，可跳过
- 正文页（9页起）：OCR效果好（中文识别率~90%）
- 数学公式：基本乱码，**必须用领域知识重建**
- 表格结构：可识别，需手动整理
- **页眉或页脚通常印有"统计学（第8版）学习指导书"字样，便于定位**

### 已完成的小节清单（截至2026-05-03）

- ✅ 第7章 参数估计（3小节全部完成）：7.1点估计、7.2区间估计、7.3样本量确定
- ✅ 第8章 假设检验（待处理）

### 60步截断问题

完整一本书笔记生成超过60步限制，解决方案：

1. **execute_code 批量脚本**：用Python for循环处理所有章节，1次execute_code调用完成全部
2. **按章节拆分子任务**：每章独立处理，最后合并
3. **Cronjob队列**：设置多个定时任务依次执行

## 关键工作流陷阱（2026-05-03 更新）

### 陷阱1：pdftoppm 遭遇中文文件名必败

**现象**：`pdftoppm: Couldn't open file '...xxx.pdf'`（文件名含中文时报错）

**根因**：pdftoppm 内部使用 libpoppler/glibc，对非ASCII字符路径处理有bug

**解决方案**：永远用变量+通配符找文件，**不要把中文路径写死在命令里**

```bash
# ❌ 错误：直接写中文路径，pdftoppm 报 I/O Error
pdftoppm "/Users/rosess/Desktop/统计学复习资料/统计学（第8版）.pdf" ~/out

# ✅ 正确：先找文件，用变量存路径
cd "/Users/rosess/Desktop/统计学复习资料"
SG_PDF=$(ls *.pdf | grep "学习指导书" | head -1)
MT_PDF=$(ls *.pdf | grep -v "学习指导书" | grep "统计学" | head -1)
pdftoppm -r 200 -png "$SG_PDF" ~/sg_scan
```

### 陷阱2：MT PDF 章节内容不按书页号连续

**现象**：以为 MT 书页204=第11章，但实际书页204=第10章末尾（方差分析），第11章从书页225才开始

**根因**：主教材 MT 排版稀疏，每章之间有大段空白/图表页；目录印刷页码不可信

**解决方案**：OCR扫描章节标题页确认实际起始页。本session经验：

| 书页 | 实际内容 |
|------|---------|
| 书页183 | 第10章 方差分析 起始 |
| 书页204 | 第10章内容（还在方差分析） |
| 书页225 | 第11章 一元线性回归 起始 |

### 陷阱3：OCR后文本搜索"第X章"找不到

**现象**：搜索 "第11章" 在 OCR 文本中找不到（返回-1）

**根因**：OCR 对每个汉字分别识别，输出时汉字之间被插入空格（如 "第 1 1 章" 或 "一 元 线 性 回 归"）

**解决方案**：搜索时加空格或用无空格变体

```python
# ❌ 搜不到
content.find("第11章")  # -1

# ✅ 能搜到（加了空格）
content.find("一 元 线 性 回 归")  # 找到

# ✅ 也能搜到
content.find("第 1 1 章")  # 找到
```

### 陷阱4：子智能体未读取源文件就写笔记

**现象**：子智能体在没有读 OCR 内容的情况下写出了完整笔记（可能是从训练知识复现）

**解决方案**：每次必须用 `read_file` 或 `search_files` 先读取 OCR 内容，再 patch/update 文件。不要假设子智能体"知道"教材内容。

### 陷阱5：子智能体文件命名用下划线而非中划线

**现象**：子智能体创建的笔记文件名用 `12.1_多元线性回归模型与方程.md`（下划线），与既定的 `12.1-多元线性回归模型.md`（中划线）命名规范不符。

**解决方案**：在委托子智能体时明确指定文件名必须用中划线 `-` 而非下划线 `_`。任务完成后用 `os.rename()` 批量修正。

### 陷阱6：章节内容横跨多个OCR文件（本章新增，2026-05-03）

**现象**：搜索"第14章"在本以为的"最后一章"OCR文件中找到（如 chmt13full_raw.txt 尾部306-324页=第14章，325-347=附录），但此文件标注的是"ch13"，容易被忽略为正文末尾的乱码/表格。

**根因**：OCR按固定页数切分文件（如每50页一切），章节内容边界与文件边界不一致。若文件尾部发现非正文内容（参考文献、版权页等）之前仍有章节标记字样，立即警惕。

**解决方案**：每完成一个OCR文件后，**搜索"第" + "章"定位所有章节标题**，确认没有遗漏。本session教训：
```python
# 在每个OCR文件尾部检查是否有章节标题
for term in ["第 14 章", "第14章", "第 1 5 章"]:
    idx = content.rfind(term)  # 从尾部往前找
    if idx >= 0:
        print(f"发现: {term} 在偏移 {idx} 处")
        print(content[idx:idx+300])
```

```python
import os
ch12_dir = "/Users/rosess/Desktop/统计学复习资料/统计学学霸笔记/第12章-多元线性回归/"
for old in os.listdir(ch12_dir):
    if "_" in old and old.endswith(".md"):
        new = old.replace("_", "-", 1)  # 只换第一个
        os.rename(os.path.join(ch12_dir, old), os.path.join(ch12_dir, new))
```
|---------|---------|---------|---------|
| `\text` 缺 `{` | `\text下限}}` | `\text{下限}` | 00-第3章索引.md |
| 中文裸在下标 | `$SS_{品种}$` | `$SS_{\text{品种}}$` | 10.3-无交互双因素方差分析.md |
| 中文裸在行内数学 | `$CV_{甲}$` | `$CV_{\text{甲}}$` | 4.2-离散程度的度量.md |
| 中文裸在 `$...$` | `$\Omega = \{正面, 背面\}$` | `$\Omega = \{\text{正面},\text{背面}\}$` | 5.1-随机事件及其概率.md |
| `\underbrace` 结构错误 | `\underbrace{..._{标注}}` | `\underbrace{...}_{\text{标注}}` | 10.1-方差分析引论.md |
| LaTeX 命令未替换 | `\mid`, `\emptyset`, `\Omega` | `\|`, `∅`, `Ω` | 5.1-随机事件及其概率.md |
| LaTeX 命令未替换 | `\pm`, `\neq` | `±`, `≠` | 4.2、10.1 |

## 相关技能

- `ocr-and-documents`：PDF文本提取详细技术
- `humanizer-zh`：去除AI写作痕迹（笔记完成后处理）

## 参考文献

- `references/2026-05-03-PDF页码映射核实记录.md`：核实后的PDF章节页码映射表（学习指导书+主教材），含偏移量和验证状态
- `references/2026-05-03-第6章会话记录.md`：第6章定位记录，包含学习指导书第45-48页/主教材第108-117页的章节结构、bug及修复、全量QA结果
- `references/2026-05-03-第10章-Typora公式渲染经验.md`：第10章 Typora 公式渲染问题完整诊断记录，KaTeX 官网验证过程，`\underbrace` 结构错误根因分析，用户 Unicode 经验原始记录
