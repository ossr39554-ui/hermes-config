# MiniMax Music 2.6 API — Confirmed Parameters (2026-05-03)

## Source
Verified from official docs at `https://platform.minimaxi.com/docs/api-reference/music-generation` via browser vision on 2026-05-03.

## `audio_setting` — Confirmed Child Attributes

The `audio_setting` object only supports these fields (no `duration`):

| Field | Type | Default | Notes |
|-------|------|---------|-------|
| `aigc_watermark` | boolean | `false` | Add AIGC watermark at end of audio |
| `lyrics_optimizer` | boolean | `false` | Auto-generate lyrics from prompt (music-2.6 only) |
| `is_instrumental` | boolean | `false` | Generate instrumental (no vocals) |
| `audio_url` | string | — | Reference audio URL (music-cover only) |
| `audio_base64` | string | — | Reference audio base64 (music-cover only) |
| `cover_feature_id` | string | — | Pre-process feature ID (music-cover only) |

**`duration` is NOT a valid field. It does not exist. Any `audio_setting.duration` in requests is silently ignored.**

## Duration by Music Type

| Type | Duration | Customizable? |
|------|----------|---------------|
| Vocal (has lyrics) | **~92–151 seconds (~1.5–2.5 min)** | No |
| Instrumental (`is_instrumental: true`) | ~42 seconds | No |

> **Correction (2026-05-05):** Earlier docs claimed vocal songs ~53s. Actual generation shows ~108s for typical Chinese pop lyrics (8-12 lines structured).
> **Verified (2026-05-06):** 10 vocal Chinese pop songs, range 92–151s. All within or near 2-3 min target. No FFmpeg extension needed for vocal music.

## Observed Duration — 10 Chinese Pop Vocal Songs (2026-05-06)

| # | Song | Duration |
|---|------|----------|
| 01 | 各自安好 | 99s |
| 02 | 不等的星 | 143s |
| 03 | 就现在 | 92s |
| 04 | 平常 | 104s |
| 05 | 记住就好 | 123s |
| 06 | 无谓之人 | 135s |
| 07 | 命定的光 | 113s |
| 08 | 如风 | 105s |
| 09 | 独行 | 111s |
| 10 | 过客 | 151s |

**Mean: ~118s. Range: 92–151s.**

## Error Codes Encountered

| Code | Message | Cause | Fix |
|------|---------|-------|-----|
| 1003 | `auth key invalid` | Bearer token missing or malformed | Must be `Authorization: Bearer <key>` exactly |
| 1004 | `login fail: Please carry the API secret key...` | Key passed in body instead of header, or key expired/rotated | Re-check key is current; user may have rotated it |
| 2061 | `your current token plan not support model, music-2.6-free` | User's plan doesn't include free tier | Switch to `music-2.6` |

## Official Rate Limits

Source: `https://platform.minimaxi.com/docs/guides/rate-limits.md` (2026-05-06)

| Limit | Free User | Paid User |
|-------|-----------|-----------|
| RPM | 3 | **120** |
| CONN (max concurrent tasks) | 3 | **20** |

> **实测（2026-05-06）：** 付费用户 20 并发，60 首约 12-20 分钟完成。图片 API 统一 10 RPM，需控制并发（建议 Semaphore(3-5) + 每请求 sleep 7秒）。

## Generation Time

- Typical: **60–150 seconds** per song (vocal Chinese pop)
- Timeout: **must use `timeout=300` (Python)**
- 付费用户：推荐 `ThreadPoolExecutor(max_workers=20)` 在 terminal background 模式跑脚本，不要在 execute_code 里 for 循环多首（会超时）

## Download: urllib over curl

The audio URL in the response (`data.audio`) is **already URL-encoded**. Passing it to shell `curl` can corrupt it (especially on macOS with Unicode filenames). Use Python `urllib.request` instead:

```python
import urllib.request, os

audio_url = result["data"]["audio"]   # already encoded, do NOT re-encode
out_path = "/path/to/song.mp3"
req = urllib.request.Request(audio_url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=120) as resp:
    with open(out_path, "wb") as f:
        f.write(resp.read())
print(f"Saved: {os.path.getsize(out_path)/1024/1024:.1f} MB")
```

Then trim the first 0.1s to remove potential encoding artifact:
```bash
ffmpeg -y -i "$out_path" -ss 0.1 -c copy "$out_path"
```

## Output Format

- `url`: MP3 download link, expires in **24 hours**
- `hex`: Base64 string (very long), permanent but impractical

## Music Model Options

| Model | Description | User Type |
|-------|-------------|-----------|
| `music-2.6` | Full model, highest RPM | Paid / Token Plan (recommended) |
| `music-cover` | Cover/remix from reference audio | Paid / Token Plan |
| `music-2.6-free` | Free tier, lower RPM, may get 2061 | All users (unreliable) |
| `music-cover-free` | Free cover tier | All users |
