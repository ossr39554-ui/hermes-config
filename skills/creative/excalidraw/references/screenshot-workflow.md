# Excalidraw → PNG Screenshot Workflow

When the user wants a downloadable PNG (not just the `.excalidraw` JSON file).

## Steps

### 1. Generate and upload
```bash
python skills/creative/excalidraw/scripts/upload.py /path/to/diagram.excalidraw
# → prints https://excalidraw.com/#json=FILE_ID,ENCRYPTION_KEY
```

### 2. Open in browser and load diagram
- Navigate to the URL
- If a "Load from link" dialog appears: click **"Replace my content"**
- Wait ~3 seconds for full render: `new Promise(r => setTimeout(r, 3000))`
- Verify all text is visible using `browser_vision`

### 3. Take screenshot
```bash
# Screenshot auto-saved by browser_navigate to:
# ~/.hermes/cache/screenshots/browser_screenshot_{hash}.png
```

### 4. Crop UI chrome (Python + PIL)
```python
from PIL import Image

src = "~/.hermes/cache/screenshots/browser_screenshot_{hash}.png"
dst = "/Users/rosess/Downloads/DIAGRAM_NAME.png"

img = Image.open(src)
w, h = img.size

# Crop: top ~80px (toolbar) and bottom ~45px (status bar)
cropped = img.crop((0, 80, w, h - 45))
cropped.save(dst, "PNG")
print(f"Saved: {dst} ({cropped.width}x{cropped.height})")
```

### 5. Verify and deliver
- Run `mcp_MiniMax_understand_image` on the cropped PNG to confirm
- Deliver the path: `/Users/rosess/Downloads/DIAGRAM_NAME.png`
- Keep the `.excalidraw` source file for future editing

## Julian's preference (2025-05-08)
> He wants the **finished PNG in Downloads**, not a link or a file path to insert into markdown.
> When he says "把成品放出来" or "放到下载文件夹" → use this exact workflow.
