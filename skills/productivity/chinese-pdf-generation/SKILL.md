---
name: chinese-pdf-generation
description: "Generate Chinese-language PDF documents from Markdown on macOS. Primary: reportlab + STHeiti. Fallback: fpdf2 + Hiragino. Avoids heavy deps (TeXLive, WeasyPrint GTK, pandoc wkhtmltopdf)."
triggers: []
---

# Chinese PDF Generation on macOS

Generate Chinese-language PDF documents from Markdown on macOS without heavy dependencies.

## Recommended: reportlab + STHeiti (Primary)

**Install:**
```bash
pip install reportlab
```

**Why better than fpdf2:** Platypus engine handles Unicode font fallback gracefully; tables, styles, and page headers/footers are first-class features, not hacky workarounds.

```python
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor, black, white
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os, re

# Register STHeiti (built-in macOS font, excellent CJK coverage)
pdfmetrics.registerFont(TTFont('STHeiti', '/System/Library/Fonts/STHeiti Light.ttc'))
pdfmetrics.registerFontFamily('STHeiti', normal='STHeiti')
```

### Unicode Replacement (CRITICAL — read before rendering)

**The core problem:** STHeiti and Hiragino Sans GB both lack glyphs for certain Latin-1 / General Punctuation characters that appear frequently in Chinese business content (prices, units, arrows). These render as blank squares or disappear entirely.

**Characters that MUST be replaced before rendering:**

| Problematic Char | Code Point | Replace With | Why |
|---|---|---|---|
| `¥` (yen sign) | U+00A5 | `￥` (U+FFE5, fullwidth yuan) | CJK fonts have U+FFE5, not U+00A5 |
| `·` (middle dot) | U+00B7 | keep or `-` | sometimes renders blank |
| `×` | U+00D7 | `x` | multiplication sign, often missing |
| `←` | U+2190 | `<-` | arrow, often missing |
| `→` | U+2192 | `->` | arrow, often missing |
| `—` | U+2014 | `-` | em dash, often missing |
| `'` `'` | U+2019/201C/201D | `'` `"` | curly quotes, often missing |
| `…` | U+2026 | `...` | ellipsis, sometimes missing |

**Safe replacement map:**
```python
replacements = {
    '\u00a5': '\uffe5',   # yen -> fullwidth yuan (RMB symbol for Chinese content)
    '\u00d7': 'x',        # multiplication
    '\u2190': '<-', '\u2192': '->',  # arrows
    '\u2014': '-',        # em dash
    '\u2019': "'", '\u201c': '"', '\u201d': '"',  # curly quotes
    '\uff08': '(', '\uff09': ')',  # fullwidth parens
    '\uff0c': ',', '\uff1a': ':', '\uff1b': ';', '\uff01': '!',  # fullwidth punctuation
    '\u2026': '...', '\u3010': '[', '\u3011': ']',  # misc
    '\u300a': '<<', '\u300b': '>>',  # angle brackets
    '\u3000': ' ', '\u3002': '.',     # ideographic space / full stop
}
for old, new in replacements.items():
    content = content.replace(old, new)
```

### reportlab Full Template

```python
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor, black, white
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os, re

pdfmetrics.registerFont(TTFont('STHeiti', '/System/Library/Fonts/STHeiti Light.ttc'))
pdfmetrics.registerFontFamily('STHeiti', normal='STHeiti')

input_path = 'input.md'
output_path = 'output.pdf'

with open(input_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Apply Unicode replacements BEFORE parsing
replacements = {
    '\u00a5': '\uffe5', '\u00d7': 'x', '\u2190': '<-', '\u2192': '->',
    '\u2014': '-', '\u2019': "'", '\u201c': '"', '\u201d': '"',
    '\uff08': '(', '\uff09': ')', '\uff0c': ',', '\uff1a': ':',
    '\uff1b': ';', '\uff01': '!', '\u2026': '...',
    '\u3010': '[', '\u3011': ']', '\u300a': '<<', '\u300b': '>>',
    '\u3000': ' ', '\u3002': '.',
}
for old, new in replacements.items():
    content = content.replace(old, new)

lines = content.split('\n')

styles = {
    'h1': ParagraphStyle('h1', fontName='STHeiti', fontSize=15, leading=22,
                          textColor=HexColor('#1a1a2e'), spaceAfter=6, spaceBefore=10, fontWeight='bold'),
    'h2': ParagraphStyle('h2', fontName='STHeiti', fontSize=12, leading=17,
                          textColor=HexColor('#2d2d44'), spaceAfter=5, spaceBefore=8, fontWeight='bold'),
    'h3': ParagraphStyle('h3', fontName='STHeiti', fontSize=10.5, leading=14,
                          textColor=HexColor('#3d3d5c'), spaceAfter=4, spaceBefore=6, fontWeight='bold'),
    'body': ParagraphStyle('body', fontName='STHeiti', fontSize=10, leading=14,
                            textColor=black, spaceAfter=3, alignment=TA_JUSTIFY),
    'bullet': ParagraphStyle('bullet', fontName='STHeiti', fontSize=10, leading=13,
                              textColor=black, spaceAfter=2, leftIndent=14),
    'th': ParagraphStyle('th', fontName='STHeiti', fontSize=8.5, leading=11,
                           textColor=white, fontWeight='bold'),
    'td': ParagraphStyle('td', fontName='STHeiti', fontSize=8.5, leading=11, textColor=black),
    'tdb': ParagraphStyle('tdb', fontName='STHeiti', fontSize=8.5, leading=11,
                            textColor=black, fontWeight='bold'),
}

def P(text, style_name):
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    return Paragraph(text, styles[style_name])

def parse_table_rows(lines, start):
    rows, i = [], start
    while i < len(lines) and lines[i].strip().startswith('|'):
        line = lines[i].strip()
        if re.match(r'^[\|\s\-\:\.]+$', line):
            i += 1; continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        if cells: rows.append(cells)
        i += 1
    return rows, i

def make_table(rows):
    if len(rows) < 2: return []
    nc = len(rows[0])
    aw = A4[0] - 40*mm
    cws = [aw/nc] * nc
    data = []
    for ri, row in enumerate(rows):
        rd = []
        for ci, cell in enumerate(row):
            pstyle = styles['th'] if ri == 0 else (styles['tdb'] if '**' in cell else styles['td'])
            cell = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', cell.strip())
            rd.append(Paragraph(cell, pstyle))
        data.append(rd)
    ts = TableStyle([
        ('BACKGROUND', (0,0), (-1,0), HexColor('#3a3a5a')),
        ('TEXTCOLOR', (0,0), (-1,0), white),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [HexColor('#f5f5f8'), HexColor('#ebebf0')]),
        ('GRID', (0,0), (-1,-1), 0.5, HexColor('#cccccc')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4), ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 5), ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ])
    return [Table(data, colWidths=cws, style=ts, repeatRows=1), Spacer(1, 3*mm)]

story = []
i = 0
while i < len(lines):
    line = lines[i].rstrip()
    if not line.strip(): i += 1; continue
    if line.startswith('# '):
        story.append(Spacer(1, 6*mm)); story.append(P(line[2:].strip(), 'h1'))
        story.append(HRFlowable(width='100%', thickness=1.5, color=HexColor('#3a3a5a'), spaceAfter=4))
    elif line.startswith('## '):
        story.append(Spacer(1, 4*mm)); story.append(P(line[3:].strip(), 'h2'))
    elif line.startswith('### '):
        story.append(Spacer(1, 3*mm)); story.append(P(line[4:].strip(), 'h3'))
    elif line.startswith('---'):
        story.append(Spacer(1, 2*mm)); story.append(HRFlowable(width='100%', thickness=0.5, color=HexColor('#dddddd'))); story.append(Spacer(1, 2*mm))
    elif line.strip().startswith('|'):
        rows, ni = parse_table_rows(lines, i)
        if rows and len(rows) >= 2: story.extend(make_table(rows))
        i = ni; continue
    elif re.match(r'^[-*]\s', line):
        story.append(P(f'\u2022 {re.sub(r"^[-*]\s*", "", line).strip()}', 'bullet'))
    elif re.match(r'^\d+\.\s', line):
        story.append(P(f'\u00b7 {re.sub(r"^\d+\.\s*", "", line).strip()}', 'bullet'))
    else:
        story.append(P(line, 'body'))
    i += 1

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont('STHeiti', 8)
    canvas.setFillColor(HexColor('#888888'))
    canvas.drawCentredString(A4[0]/2, 12*mm, f'- {doc.page} -')
    canvas.restoreState()

doc = SimpleDocTemplate(output_path, pagesize=A4,
                        leftMargin=20*mm, rightMargin=20*mm,
                        topMargin=20*mm, bottomMargin=20*mm)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"OK: {output_path}, {os.path.getsize(output_path)/1024:.1f} KB")
```

## Fallback: fpdf2 + Hiragino Sans GB (Has Unicode Issues)

**Install:**
```bash
pip install fpdf2 markdown
```

**Font path:** `/System/Library/Fonts/Hiragino Sans GB.ttc`

**Known issues with fpdf2:**
- `¥` (U+00A5), `·` (U+00B7), `×` (U+00D7), `←` (U+2190), `→` (U+2192), `—` (U+2014) render as blank squares — MUST apply Unicode replacement above before rendering
- Italic font (`'I'`) must be explicitly registered or `set_font` raises `Undefined font`
- `uni=True` is deprecated in fpdf2 2.5.1+ — omit it, Unicode is on by default
- Does NOT parse Markdown — custom render loop required

## What DOES NOT Work on macOS

| Approach | Why It Failed |
|----------|--------------|
| WeasyPrint | Requires `libgobject-2.0-0` — GTK/GObject libraries absent on clean macOS |
| Pandoc + wkhtmltopdf | `wkhtmltopdf` not installed; also requires xelatex/lualatex/pdflatex not present |
| Pandoc + xelatex/lualatex | TeXLive not installed on this macOS |
| Playwright/Chromium | Chromium not installable in this environment (`python3.14` incompatible) |
| Browser print-to-PDF | `window.print()` opens OS dialog — no headless auto-save |

## Available macOS Fonts for Chinese

| Font | Path | Notes |
|------|------|-------|
| **STHeiti Light** | `/System/Library/Fonts/STHeiti Light.ttc` | Recommended — excellent CJK + Latin coverage |
| Hiragino Sans GB | `/System/Library/Fonts/Hiragino Sans GB.ttc` | Good CJK, weaker Latin punctuation |
| PingFang SC | System font | Works but less tested |
| ZiTiQuanXinYiGuanHeiTi | `~/Library/Fonts/` | User custom font — register separately |

## Tested Environment

- macOS (Apple Silicon)
- Python 3.12 (homebrew miniforge)
- reportlab (latest)
- fpdf2 2.8.x (deprecated approach)
- Font: STHeiti Light.ttc (54MB, built-in)
