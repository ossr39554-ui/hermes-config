# Standalone Text Pattern (Recommended)

**When to use this:** Any time you want text inside a shape (card, rectangle, etc.).
It is more reliable than container-bound text across all Excalidraw versions and browsers.

**Rule:** Never use `containerId` + `boundElements`. Use standalone `text` elements with
explicit `x`/`y` coordinates positioned inside the shape.

---

## Pattern: Card with Multiple Text Lines

```json
[
  {
    "type": "rectangle",
    "id": "card1",
    "x": 50,
    "y": 85,
    "width": 210,
    "height": 250,
    "roundness": { "type": 3 },
    "backgroundColor": "#a5d8ff",
    "fillStyle": "solid",
    "strokeColor": "#4a9eed",
    "strokeWidth": 2
  },
  {
    "type": "text",
    "id": "txt1_year",
    "x": 65,
    "y": 95,
    "width": 180,
    "height": 24,
    "text": "2023",
    "fontSize": 20,
    "fontFamily": 1,
    "strokeColor": "#1e1e1e",
    "originalText": "2023",
    "autoResize": true
  },
  {
    "type": "text",
    "id": "txt1_name",
    "x": 65,
    "y": 125,
    "width": 180,
    "height": 26,
    "text": "ChatGPT 爆发",
    "fontSize": 20,
    "fontFamily": 1,
    "strokeColor": "#1e1e1e",
    "originalText": "ChatGPT 爆发",
    "autoResize": true
  },
  {
    "type": "text",
    "id": "txt1_role",
    "x": 65,
    "y": 158,
    "width": 180,
    "height": 20,
    "text": "陪聊的百科全书",
    "fontSize": 14,
    "fontFamily": 1,
    "strokeColor": "#757575",
    "originalText": "陪聊的百科全书",
    "autoResize": true
  }
]
```

## Key fields on every text element

| Field | Required | Value |
|-------|----------|-------|
| `type` | yes | `"text"` |
| `id` | yes | unique string |
| `x`, `y` | yes | top-left of the text block |
| `width` | yes | approximate width hint |
| `height` | yes | approximate height hint |
| `text` | yes | the actual string |
| `fontSize` | yes | ≥16 for body, ≥20 for headings |
| `fontFamily` | yes | always `1` (hand-drawn font) |
| `strokeColor` | yes | `#1e1e1e` for body, `#757575` for secondary |
| `originalText` | yes | must equal `text` |
| `autoResize` | yes | always `true` |

## Common mistakes

- Forgetting `originalText` → text won't reflow properly
- Using `containerId` on the text → renders inconsistently in browsers
- `fontSize` below 14 → hard to read in exported PNGs
- Text `x`/`y` outside the parent shape bounds → looks disconnected
