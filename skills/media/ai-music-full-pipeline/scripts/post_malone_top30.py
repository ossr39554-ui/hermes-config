#!/usr/local/bin/python3
"""
Post Malone Top 30 单曲排行榜抓取脚本
来源：Wikipedia Post Malone Discography（Lead + Featured Singles）
输出：/Users/rosess/Desktop/AI 音乐比赛 20-50/Post malon 二创/Post_Malone_Top30.xlsx
依赖：openpyxl
"""
import urllib.request, json, ssl, re, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ctx = ssl._create_unverified_context()

# ── Config ────────────────────────────────────────────────────────────────────
OUT_DIR = "/Users/rosess/Desktop/AI 音乐比赛 20-50/Post malon 二创"
OUT_FILE = f"{OUT_DIR}/Post_Malone_Top30.xlsx"

# ── Wikipedia API fetch ────────────────────────────────────────────────────────
# Section 7 = As lead artist singles
# Section 8 = As featured artist singles
sections_data = {}
for idx, role in [(7, "lead"), (8, "featured")]:
    url = (f"https://en.wikipedia.org/w/api.php"
           f"?action=parse&page=Post_Malone_discography&prop=wikitext&section={idx}&format=json")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    resp = urllib.request.urlopen(req, timeout=30, context=ctx)
    data = json.loads(resp.read())
    sections_data[role] = data["parse"]["wikitext"]["*"]

# ── Parsing helpers ───────────────────────────────────────────────────────────
def clean_text(text):
    text = re.sub(r'\[\[([^\]|]+?)(?:\|[^\]]+)?\]\]', r'\1', text)
    text = re.sub(r'\[([^\]]+)\]', r'\1', text)
    text = re.sub(r'<ref[^>]*>.*?</ref>', '', text, flags=re.DOTALL)
    text = re.sub(r'{{efn[^}]*\|[^}]*}}', '', text)
    text = re.sub(r'{{[^}]*}}', '', text)
    return text

def parse_wikitext(wikitext, role):
    songs = []
    rows = re.split(r'\n\|-\n', wikitext)
    current_year = None

    for row in rows:
        if 'scope="row"' not in row:
            continue

        # Title
        m = re.search(r'scope="row"\|\s*"?\[\[([^\]|]+?)(?:\|[^\]]+)?\]\]"?', row)
        if not m:
            continue
        title = m.group(1).strip()
        title = re.sub(r'\s*\(.*?\)', '', title).strip()
        title = title.split('#')[0].strip()

        # Featured
        feat_m = re.findall(r'featuring\s+\[\[([^\]]+)\]\]', row)
        featured = feat_m[0] if feat_m else ""

        # Year
        year_m = re.search(r'rowspan="\d+"\|\s*(\d{4})', row)
        if year_m:
            current_year = year_m.group(1)
        year = current_year or "N/A"

        # Chart positions — find the line with || digits ||
        chart_line = None
        for ln in row.split('\n'):
            if re.search(r'\|\s*\d+\s*\|\|', ln):
                chart_line = ln
                break
        if not chart_line:
            continue

        cleaned = clean_text(chart_line).lstrip('|').strip()
        cells = re.split(r'\|\|', cleaned)

        chart_vals = []
        for cell in cells:
            cell_s = cell.strip()
            if not cell_s or cell_s.startswith('*'):
                continue
            skip = any(k in cell_s for k in
                       ['scope', 'rowspan', 'title', 'RIAA', 'ARIA',
                        'BPI', 'MC:', 'RMNZ', 'GLF', 'IFPI', "''"])
            if skip:
                continue
            # 关键：cell 内含管道（如 "| 8"）时 strip 后仍带 |，
            # 所以不用 ^\d+$ 严格要求，改用搜索任意位置的数字
            m_num = re.search(r'(\d+)', cell_s)
            if m_num:
                chart_vals.append(m_num.group(1))
            elif cell_s in ('—', '–'):
                chart_vals.append('—')

        # peaks: US, AUS, CAN, DEN, IRE, NLD, NOR, NZ, SWE, UK
        us_peak  = chart_vals[0] if len(chart_vals) > 0 else '—'
        aus_peak = chart_vals[1] if len(chart_vals) > 1 else '—'
        can_peak = chart_vals[2] if len(chart_vals) > 2 else '—'
        uk_peak  = chart_vals[9] if len(chart_vals) > 9 else '—'

        # Album
        album_m = re.search(r"''([^']+)''", row)
        album = album_m.group(1) if album_m else ""

        # RIAA
        riaa_m = re.findall(r'RIAA:\s*([^\n<]+)', row)
        riaa = riaa_m[0].strip() if riaa_m else ""

        songs.append({
            "title": title, "year": year,
            "us_hot_100": us_peak, "aus_peak": aus_peak,
            "can_peak": can_peak, "uk_peak": uk_peak,
            "featured": featured, "album": album,
            "riaa": riaa, "role": role
        })

    return songs

# ── Run ───────────────────────────────────────────────────────────────────────
lead = parse_wikitext(sections_data["lead"], "lead")
feat = parse_wikitext(sections_data["featured"], "featured")
all_songs = lead + feat

def sort_key(s):
    us = int(s["us_hot_100"]) if s["us_hot_100"].isdigit() else 999
    uk = int(s["uk_peak"]) if s["uk_peak"].isdigit() else 999
    return (us, uk, s["title"])

all_songs.sort(key=sort_key)
top30 = all_songs[:30]

# ── Write Excel ───────────────────────────────────────────────────────────────
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Post Malone Top 30"

header_font  = Font(name="Arial", bold=True, color="FFFFFF", size=11)
header_fill  = PatternFill("solid", fgColor="2D2D2D")
header_align = Alignment(horizontal="center", vertical="center")
cell_align   = Alignment(horizontal="center", vertical="center")
cell_align_l = Alignment(horizontal="left",   vertical="center")
row_alt      = PatternFill("solid", fgColor="F5F5F5")
border = Border(
    left=Side(style='thin', color='CCCCCC'),
    right=Side(style='thin', color='CCCCCC'),
    top=Side(style='thin', color='CCCCCC'),
    bottom=Side(style='thin', color='CCCCCC')
)

headers    = ["排名","歌曲名","年份","US Hot 100\n最高位","AUS\n最高位","CAN\n最高位",
              "UK Singles\n最高位","合作艺人","专辑","RIAA 认证","身份"]
col_widths = [6, 26, 8, 12, 10, 10, 12, 18, 18, 22, 8]

for col, (h, w) in enumerate(zip(headers, col_widths), 1):
    c = ws.cell(row=1, column=col, value=h)
    c.font = header_font; c.fill = header_fill
    c.alignment = header_align; c.border = border
    ws.column_dimensions[get_column_letter(col)].width = w
ws.row_dimensions[1].height = 32

for ri, song in enumerate(top30, 2):
    fill = row_alt if ri % 2 == 0 else None
    us_val = song["us_hot_100"]
    row_data = [
        ri-1, song["title"], song["year"],
        us_val, song["aus_peak"], song["can_peak"], song["uk_peak"],
        song["featured"], song["album"], song["riaa"], song["role"]
    ]
    for ci, val in enumerate(row_data, 1):
        c = ws.cell(row=ri, column=ci, value=val)
        c.border = border
        if fill: c.fill = fill
        c.font = Font(name="Arial", size=11,
                      bold=(ci == 1),
                      color=("FF0000" if ci == 4 and us_val == "1" else None))
        c.alignment = cell_align_l if ci == 2 else cell_align

ws.freeze_panes = "A2"
wb.save(OUT_FILE)
print(f"Saved: {OUT_FILE}  ({len(top30)} songs)")
