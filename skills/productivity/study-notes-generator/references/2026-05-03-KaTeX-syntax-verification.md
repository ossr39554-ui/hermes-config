# KaTeX 语法验证记录（2026-05-03）

## 验证方法
- 访问 katex.org，用官方 "Try" 页面实时渲染测试
- 输入 LaTeX → 查看右侧输出区域是否正常渲染

## 关键结论

### \underbrace / \overbrace 结构（最重要）

**标准 LaTeX 双参数结构（KaTeX 和 MathJax 都支持）：**
```latex
\underbrace{内容}_{标注}
\overbrace{内容}^{标注}
```

**实测 KaTeX 渲染验证（2026-05-03）：**
- ✅ `\underbrace{SST}_{总平方和}` — 无 \text{}，正常渲染
- ✅ `\underbrace{SST}_{\text{总平方和}}` — 有 \text{}，正常渲染
- ✅ `\overbrace{x+x+\cdots+x}^{n\text{ times}}` — KaTeX 官方示例，正常渲染
- ✅ `\underbrace{\text{组内误差（SSE）}}_{\text{同一水平内的随机波动}}` — 双参数都在括号外，正常渲染

**真正有问题的写法（内容区里嵌套了下标）：**
```latex
% ❌ 错误：标注的 _{} 被包进了内容的主括号内
\underbrace{\text{组内误差（SSE）}_{同一水平内的随机波动}}

% 正确：标注在内容括号外面
\underbrace{\text{组内误差（SSE）}}_{\text{同一水平内的随机波动}}
```

**根本原因**：`\underbrace` 是两个独立参数 `{内容}` 和 `{标注}`，错误写法把 `_{标注}` 写在了内容右括号 `}` 里面，KaTeX 把 `_{...}` 理解成了对 `\text{...}` 的下标修饰。

### \text{} 在下标里的情况

| 写法 | KaTeX 渲染 |
|------|-----------|
| `\underbrace{SST}_{总平方和}` | ✅ 正常 |
| `\underbrace{SST}_{\text{总平方和}}` | ✅ 正常 |

结论：中文下标可以裸写，也可以套 `\text{}`，都能正常渲染。**不必刻意避免 `\text{}`。**

## 相关文件（本次修复）

- `10.1-方差分析引论.md` 第33行 — 修复 `\underbrace{..._{...}}` → `\underbrace{...}_{...}`
- `10.3-无交互作用的双因素方差分析.md` 第38行 — 同样结构问题
- `10.4-有交互作用的双因素方差分析.md` 第30行 — 同样结构问题

## QA 脚本改进

之前的正则 `\\underbrace[^}]*_{\s*\\text\{` 有根本性 bug：`[^}]` 遇到第一个 `}` 就停了（`\underbrace{SST}` 的 `}`），无法继续往后匹配 `\text{...}` 里的内容。

换用括号匹配算法：找到 `\underbrace{` 后逐字符扫描，追踪括号深度，遇到 `\underbrace` 内容区闭合的 `}` 时停止，检查内容区（start 到 i-1）内是否有 `_{`。

## 参考资料
- KaTeX 官方 "Try" 页面：https://katex.org/
- KaTeX Supported Functions：https://katex.org/docs/supported.html
