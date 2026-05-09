# Chinglish 修正参考手册

本文件记录中文使用者英文写作中的常见非地道表达（Chinglish），供审阅/修正英文文本时参考。
与 `humanizer-zh` 的 AI-isms 不同，这里处理的是**非母语英文表达**，即语法正确但native speaker不会那样说的表达。

---

## 一、中式英语高频错误模式

### 1. 硬译中文概念（最常见）

| 中式表达 | 问题 | 地道表达 |
|----------|------|----------|
| too much internal heat | "内热"是中医概念，英文无此说法 | your body is too heated up / you're a bit heated up |
| have a bowl of herbal tea（连续祈使句） | 母语者不用两个连续祈使句 | Here, drink this herbal tea. |
| burning betrayal | "灼热的背叛感"直译，burning betrayal用力过猛 | a total betrayal / felt like a betrayal |
| like someone I just read about | "someone"不能指代书中读到的事物 | like something I just read about |
| What's more tragic than... | 修辞性反问在日常对话中太重 | Can anything be more tragic than... |
| You are comparing...（现在进行时） | 刚反应过来应用过去时 | Did you just compare... |
| behind the burn | "behind"描述味道层次不自然 | right after the burn / past the burn |
| it's a long word | "word"在这里概念不对，long形容"说出口很长" | it's a mouthful (of words) / it's not concise |
| Taste the bitter first | bitter作名词不自然 | Taste the bitterness first |
| We Chinese call this | 缺少冠词 | We Chinese call it... / In Chinese we call this... |

### 2. 标点和连词问题

| 问题 | 示例 | 修正 |
|------|------|------|
| 逗号并列两个独立句 | "it's healthy, it's tradition" | "it's healthy — it's tradition" / "it's healthy and it's tradition" |
| 缺少逻辑连接 | 连续完整句无连词 | 用 and / but /破折号连接 |

### 3. 语气和语体不匹配

- **哈姆雷特式引用**：口语场景直接引用"To be, or not to be"原文已属夸张；长引用（如"Whether 'tis nobler in the mind to suffer..."）在日常对话中显得over-dramatic。应改为更简洁的版本或用母语描述。
- **"long word"的中式理解**：中文里说"这是一个很长的词"指"这个词组很长/说出口很长"，但英文里"word"默认指单词。应改为"it's a mouthful"或"it's not concise"。

---

## 二、openpyxl 读取含中文 Excel 的 unicode 陷阱

当 Excel 文件包含中文内容时，单元格中的特殊字符需要精确匹配：

### 常见问题字符

```python
# openpyxl 读取中常见的 unicode 字符（需要精确匹配，不能用 ASCII 替换）
U+2018  # ' 左单引号（opening single quote）
U+2019  # ' 右单引号（closing single quote/apostrophe）
U+201C  # " 左双引号（opening double quote）
U+201D  # " 右双引号（opening double quote）
U+FF0C  # ， 全角逗号（中文逗号）
U+3000  # 　 全角空格（ideographic space）
```

### 调试方法

```python
# 当字符串替换不生效时，逐字符检查 unicode 码点
for c in text[idx:idx+20]:
    print(f"U+{ord(c):04X} = {repr(c)}")
```

### 替换示例

```python
# 替换 curly apostrophe（U+2019）
text = text.replace("\u2019", "'")  # ' → '

# 替换全角逗号
text = text.replace("\uFF0C", ",")

# 替换时保留原有字符（不转ASCII）
new_text = old_text.replace("\u2018tis", "\u2018tis")  # 保留原引号
```

### 读取后重新写入的注意事项

openpyxl 读取时保留原有 unicode 字符。写入时若指定了ASCII，可能导致字符丢失或变形。建议始终保留原始字符集，不要强制转换为 ASCII。

---

## 三、审阅流程建议

对于英文脚本/文档的 Chinglish 审查：

1. **先通读，不动刀** — 第一遍识别所有不自然表达
2. **分类** — 区分"中式硬译"和"地道但可用"
3. **查语义是否保留** — 修正时不改变原意
4. **查语气匹配** — 口语脚本 vs 书面语，调整尺度不同
5. **大声朗读** — 不地道的表达读出来会明显别扭
